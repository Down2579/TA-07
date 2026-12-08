import json
from unittest.mock import Mock

import fakeredis
import pytest

from api.redis_context_store import RedisContextStore, InvalidContext, VersionConflict
from tests.api_test_client import api_client
from tests.test_http_api import post


def test_restart_preserves_owner_version_and_full_context():
    server = fakeredis.FakeServer()
    state = {"conversation": {"references": ["P001"], "choice": None},
             "_tuturin_entity_pending": {"options": [{"id": "P002"}]}, "other": [True, 0]}
    first = RedisContextStore(fakeredis.FakeRedis(server=server), 90)
    with first.turn("demo", 0, owner="A") as (ctx, version):
        ctx.update(state)
        assert version == 1
    assert 0 < first.client.ttl("tuturin:context:demo") <= 90
    first.close()
    second = RedisContextStore(fakeredis.FakeRedis(server=server), 90)
    with pytest.raises(VersionConflict), second.turn("demo", 0, owner="A"):
        pytest.fail()
    with second.turn("demo", 1, owner="A") as (ctx, version):
        assert ctx == state and version == 2
    assert json.loads(second.client.get("tuturin:context:demo"))["version"] == 2
    second.close()


def test_invalid_state_rolls_back():
    store = RedisContextStore(fakeredis.FakeRedis(), 12)
    with store.turn("demo", 0, owner="A") as (ctx, _):
        ctx["last"] = "ok"
    with pytest.raises(InvalidContext), store.turn("demo", 1, owner="A") as (ctx, _):
        ctx["bad"] = (1, 2)
    with store.turn("demo", 1, owner="A") as (ctx, _):
        assert ctx == {"last": "ok"}


def test_unavailable_before_turn_blocks_pipeline_and_readiness():
    server = fakeredis.FakeServer()
    server.connected = False
    factory = Mock()
    with api_client(factory, server=server) as client:
        for response in (post(client, "q"), client.get("/health/ready")):
            assert response.status_code == 503
            assert response.json()["detail"]["dependency"] == "redis"
        assert client.get("/health/live").status_code == 200
        factory.assert_not_called()


def test_changed_owner_binding_cannot_be_overwritten_during_first_turn():
    server = fakeredis.FakeServer()
    first, other = [RedisContextStore(fakeredis.FakeRedis(server=server), 30) for _ in range(2)]
    with pytest.raises(VersionConflict):
        with first.turn("demo", 0, owner="A") as (old, _):
            with other.turn("demo", 0, owner="B") as (new, _):
                new["value"] = "B"
            old["value"] = "A"
    with other.turn("demo", 1, owner="B") as (ctx, _):
        assert ctx == {"value": "B"}


def test_corrupt_record_never_becomes_new_conversation():
    store = RedisContextStore(fakeredis.FakeRedis(), 12)
    store.client.set("tuturin:context:demo", "[]")
    with pytest.raises(InvalidContext), store.turn("demo", 0, owner="A"):
        pytest.fail()
    assert store.client.get("tuturin:context:demo") == b"[]"
