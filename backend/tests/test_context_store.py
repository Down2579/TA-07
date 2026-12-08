import pytest

from api.context_store import InMemoryContextStore, InvalidContext, VersionConflict


def test_store_preserves_full_context_and_version():
    store = InMemoryContextStore()
    assert store.read("a") == (0, {})
    with store.turn("a", 0) as (ctx, version):
        assert version == 1
        original = ctx
        ctx.update(conversation={"last_turn": "1"}, _tuturin_entity_pending={"options": ["A"]})
    with store.turn("a", 1) as (ctx, version):
        assert ctx is original
        assert ctx["_tuturin_entity_pending"]["options"] == ["A"]
        assert ctx["conversation"]["last_turn"] == "1" and version == 2
        ctx.clear()
    assert store.read("a") == (2, {}) and store.read("b") == (0, {})


def test_conflict_and_rollback():
    store = InMemoryContextStore()
    with store.turn("a", 0) as (ctx, _):
        ctx["selected"] = "first"
    with pytest.raises(VersionConflict), store.turn("a", 0):
        pytest.fail("Stale turn ran")
    with pytest.raises(RuntimeError), store.turn("a", 1) as (ctx, _):
        ctx.clear()
        raise RuntimeError()
    version, copy = store.read("a")
    copy.clear()
    assert version == 1 and store.read("a")[1]["selected"] == "first"


@pytest.mark.parametrize("value", [object(), float("nan"), float("inf"), (1, 2), {1: "value"}])
def test_invalid_context_never_committed(value):
    store = InMemoryContextStore()
    with pytest.raises(InvalidContext), store.turn("a", 0) as (ctx, _):
        ctx["invalid"] = value
    assert store.read("a") == (0, {})
