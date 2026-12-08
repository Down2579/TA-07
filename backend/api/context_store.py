"""Single-process development store. A successful turn commits its complete context."""
from contextlib import contextmanager
import json
from threading import Lock


class VersionConflict(Exception):
    pass


class InvalidContext(ValueError):
    pass


def encode_context(context):
    try:
        snapshot = json.dumps(context, ensure_ascii=False, allow_nan=False)
        if json.loads(snapshot) != context:
            raise ValueError("lossy JSON conversion")
    except (ValueError, TypeError, RecursionError) as exc:
        raise InvalidContext("Context must round-trip through strict JSON") from exc
    return snapshot


class InMemoryContextStore:
    def __init__(self):
        self._entries = {}
        self._lock = Lock()

    def read(self, conversation_id):
        with self._lock:
            version, context = self._entries.get(conversation_id, (0, {}))
            return version, json.loads(encode_context(context))

    @contextmanager
    def turn(self, conversation_id, expected_version):
        # Serialize use of the single pipeline, including turns from different chats.
        with self._lock:
            version, context = self._entries.get(conversation_id, (0, {}))
            if expected_version != version:
                raise VersionConflict()
            snapshot = encode_context(context)
            try:
                yield context, version + 1
                encode_context(context)
                self._entries[conversation_id] = (version + 1, context)
            except BaseException:
                context.clear()
                context.update(json.loads(snapshot))
                raise
