"""Explicit opt-in smoke test. Writes UUID-scoped records with 30-second TTL."""
import os
from uuid import uuid4

import pytest
from redis import Redis

from api.redis_context_store import RedisContextStore
from api.schemas import TurnRequest, project_turn


def test_real_redis_replay_across_clients():
    url = os.environ.get("TUTURIN_TEST_REDIS_URL")
    if not url:
        pytest.skip("Set TUTURIN_TEST_REDIS_URL to an isolated Redis test database")
    request = TurnRequest(conversation_id="smoke-" + uuid4().hex, turn_id=uuid4(),
                          question="reset", expected_version=0)
    def first(context, version):
        context["smoke"] = True
        return project_turn(request, version=version, result=dict(
            success=True, status="CONTEXT_RESET", question="reset", message="ok", metadata={})).to_json()

    def replay(context, version):
        pytest.fail("Committed turn executed twice")

    responses = []
    for process in (first, replay):
        with Redis.from_url(url, socket_timeout=2, socket_connect_timeout=2) as client:
            store = RedisContextStore(client, 30, replay_ttl=30)
            responses.append(store.execute_turn("test", request, process))
    assert responses[0] == responses[1] and responses[0][0] == 200
