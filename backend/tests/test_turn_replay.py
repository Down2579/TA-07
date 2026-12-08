"""Stage 3B HTTP tests using Redis protocol emulation and event-gated pipeline calls."""
from concurrent.futures import ThreadPoolExecutor
import json
from threading import Event
from unittest.mock import Mock
from uuid import uuid4

import fakeredis
import pytest
from redis.exceptions import ConnectionError as RedisConnectionError

from tests.api_test_client import api_client
from tests.test_http_api import post


@pytest.fixture
def service():
    server = fakeredis.FakeServer()
    resources = Mock()

    def run(question, user_context):
        user_context.setdefault("questions", []).append(question)
        return dict(success=True, status="COMPLETED", question=question, message="ok", metadata={})

    resources.pipeline.run.side_effect = run
    with api_client(Mock(return_value=resources), server=server) as client:
        yield client, resources.pipeline.run, client.app.state.store, server


def state(store, chat="chat-1"):
    raw = store.client.get("tuturin:context:" + chat)
    return json.loads(raw) if raw else None


def assert_error(response, status, code):
    assert response.status_code == status
    assert response.json()["detail"]["code"] == code


def test_lost_response_replay_after_later_turn(service):
    client, run, store, _ = service
    turn = str(uuid4())
    original = post(client, "q", turn_id=turn)
    assert original.status_code == 200
    assert post(client, "next", version=1).status_code == 200
    replay = post(client, "q", turn_id=turn)
    assert replay.status_code == original.status_code and replay.content == original.content
    assert run.call_count == 2
    assert state(store) == dict(owner="user-A", version=2, context={"questions": ["q", "next"]})
    assert 0 < store.client.ttl(store.client.keys("tuturin:reply:*")[0]) <= store.ttl


@pytest.mark.parametrize("q,v", [("changed", 0), ("q", 1)])
def test_changed_payload(service, q, v):
    client, run, store, _ = service
    turn = str(uuid4())
    assert post(client, "q", turn_id=turn).status_code == 200
    before = state(store)
    assert_error(post(client, q, version=v, turn_id=turn), 409, "IDEMPOTENCY_KEY_REUSED")
    assert run.call_count == 1 and state(store) == before


@pytest.mark.parametrize("race", ["same", "different_turn", "different_chat", "lost", "takeover", "stale"])
def test_concurrent_turns(service, race):
    client, run, store, _ = service
    entered, release = Event(), Event()
    normal = run.side_effect
    def gated(question, user_context):
        if question == "first":
            entered.set()
            assert release.wait(8)
        return normal(question, user_context)
    run.side_effect = gated
    turn = str(uuid4())
    with ThreadPoolExecutor(1) as pool:
        first = pool.submit(post, client, "first", turn_id=turn)
        try:
            assert entered.wait(5)
            if race in ("same", "different_turn"):
                response = post(client, "first", turn_id=turn if race == "same" else str(uuid4()))
                assert_error(response, 409, "TURN_IN_PROGRESS")
            elif race == "different_chat":
                assert post(client, "parallel", chat="other").status_code == 200
                assert state(store, "other")["context"] == {"questions": ["parallel"]}
            elif race in ("lost", "takeover"):
                store.client.delete("tuturin:lease:chat-1")
                if race == "takeover":
                    assert post(client, "new").status_code == 200
            else:
                store.client.set("tuturin:context:chat-1", json.dumps(dict(owner="user-A", version=4, context={})))
        finally:
            release.set()
        response = first.result()
    if race in ("lost", "takeover", "stale"):
        assert_error(response, 409, "VERSION_CONFLICT")
        if race == "lost":
            assert state(store) is None
        elif race == "takeover":
            assert state(store)["context"] == {"questions": ["new"]}
        else:
            assert state(store)["version"] == 4 and state(store)["context"] == {}
    else:
        assert response.status_code == 200 and state(store)["version"] == 1
    assert run.call_count == (2 if race in ("different_chat", "takeover") else 1)


def test_renewal_while_pipeline_waits(service, monkeypatch):
    from api.conversation_lease import ConversationLease
    client, run, store, _ = service
    store.lease_seconds = 1
    renewed = Event()
    original = ConversationLease._change
    renewals = []
    def observe(self, *, renew):
        result = original(self, renew=renew)
        if renew and result:
            renewals.append(result)
            if len(renewals) >= 4:
                renewed.set()
        return result
    monkeypatch.setattr(ConversationLease, "_change", observe)
    normal = run.side_effect
    def slow(question, user_context):
        assert renewed.wait(5)
        return normal(question, user_context)
    run.side_effect = slow
    assert post(client, "q").status_code == 200
    assert run.call_count == 1 and state(store)["version"] == 1


@pytest.mark.parametrize("failure", ["pipeline", "projection", "json", "commit", "read"])
def test_failure_before_commit(service, failure):
    client, run, store, server = service
    assert post(client, "old").status_code == 200
    before = state(store)
    normal = run.side_effect
    def fail(question, user_context):
        result = normal(question, user_context)
        if failure == "pipeline":
            raise ValueError("private")
        if failure == "projection":
            return {}
        if failure == "json":
            user_context["bad"] = set()
        if failure == "commit":
            server.connected = False
        return result
    run.side_effect = fail
    if failure == "read":
        server.connected = False
    try:
        response = post(client, "new", version=1)
    finally:
        server.connected = True
    code = {"json": "INVALID_CONTEXT", "commit": "NOT_READY", "read": "NOT_READY"}.get(failure, "INTERNAL_ERROR")
    assert_error(response, 503 if code == "NOT_READY" else 500, code)
    assert run.call_count == (1 if failure == "read" else 2)
    assert state(store) == before and len(store.client.keys("tuturin:reply:*")) == 1


@pytest.mark.parametrize("bad", ["[]", '{"status":200}', "truncated"])
def test_corrupt_replay_fails_closed(service, bad):
    client, run, store, _ = service
    turn = str(uuid4())
    assert post(client, "q", turn_id=turn).status_code == 200
    key, = store.client.keys("tuturin:reply:*")
    store.client.set(key, bad)
    assert_error(post(client, "q", turn_id=turn), 500, "INVALID_CONTEXT")
    assert run.call_count == 1 and state(store)["version"] == 1


def test_failed_renewal_fences_commit_even_if_token_survives(service, monkeypatch):
    from api.conversation_lease import ConversationLease
    client, run, store, _ = service
    store.lease_seconds = 1
    failed = Event()
    original = ConversationLease._change
    def disconnect(self, *, renew):
        if renew:
            failed.set()
            raise RedisConnectionError()
        return original(self, renew=renew)
    monkeypatch.setattr(ConversationLease, "_change", disconnect)
    normal = run.side_effect
    def slow(question, user_context):
        assert failed.wait(5)
        return normal(question, user_context)
    run.side_effect = slow
    assert_error(post(client, "q"), 503, "NOT_READY")
    assert run.call_count == 1 and state(store) is None
    assert not store.client.keys("tuturin:reply:*")


def test_expired_reply_uses_normal_version_check(service):
    client, run, store, _ = service
    turn = str(uuid4())
    assert post(client, "q", turn_id=turn).status_code == 200
    key, = store.client.keys("tuturin:reply:*")
    store.client.expire(key, 0)
    assert_error(post(client, "q", turn_id=turn), 409, "VERSION_CONFLICT")
    assert run.call_count == 1 and state(store)["version"] == 1
