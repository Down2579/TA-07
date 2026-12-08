"""Redis-backed conversation state. One expiring record binds owner and context."""
import json
import os
import re
from contextlib import contextmanager
from hashlib import sha256
from uuid import uuid4

from redis import Redis
from redis.exceptions import RedisError, WatchError

from .context_store import InvalidContext, VersionConflict, encode_context
from .conversation_lease import ConversationLease, StoreUnavailable, TurnConflict, watch_conflict
from .schemas import TurnResponse


def digest(parts):
    canonical = json.dumps(parts, ensure_ascii=False, separators=(",", ":"))
    return sha256(canonical.encode()).hexdigest()


class RedisContextStore:
    def __init__(self, client, ttl, replay_ttl=86400, lease_seconds=60):
        if min(ttl, replay_ttl, lease_seconds) <= 0 or max(ttl, replay_ttl, lease_seconds) > 2147483647:
            raise ValueError("Invalid TTL")
        self.client = client
        self.ttl = ttl
        self.replay_ttl = min(replay_ttl, ttl)
        self.lease_seconds = lease_seconds

    @classmethod
    def from_environment(cls):
        client = Redis.from_url(
            os.environ.get("REDIS_URL", "redis://127.0.0.1:6379/0"),
            socket_connect_timeout=2, socket_timeout=2, retry_on_timeout=False,
        )
        return cls(client, int(os.environ.get("REDIS_CONTEXT_TTL_SECONDS", "86400")),
                   int(os.environ.get("REDIS_IDEMPOTENCY_TTL_SECONDS", "86400")),
                   int(os.environ.get("REDIS_TURN_LEASE_SECONDS", "60")))

    def check(self):
        try:
            if not self.client.ping():
                raise StoreUnavailable()
        except (RedisError, OSError) as exc:
            raise StoreUnavailable() from exc

    def close(self):
        self.client.close()

    @staticmethod
    def _decode(raw, owner):
        if raw is None:
            return 0, {}
        try:
            record = json.loads(raw)
            version = record["version"]
            context = record["context"]
            if not isinstance(record["owner"], str) or type(version) is not int or version < 1:
                raise ValueError()
            if not isinstance(context, dict):
                raise ValueError()
            if record["owner"] != owner:
                # Same public conflict as a stale or missing conversation version.
                raise VersionConflict()
            encode_context(context)
            return version, context
        except (KeyError, ValueError, TypeError, RecursionError) as exc:
            raise InvalidContext("Invalid stored context") from exc

    @contextmanager
    def turn(self, conversation_id, expected_version, *, owner):
        key = "tuturin:context:" + conversation_id
        with self.client.pipeline() as tx:
            try:
                tx.watch(key)
                version, context = self._decode(tx.get(key), owner)
            except (RedisError, OSError) as exc:
                raise StoreUnavailable() from exc
            if expected_version != version:
                raise VersionConflict()
            yield context, version + 1
            record = encode_context(dict(owner=owner, version=version + 1, context=context))
            try:
                # Detect concurrent creation, replacement or expiry of the binding.
                tx.multi()
                tx.set(key, record, ex=self.ttl)
                tx.execute()
            except WatchError as exc:
                # redis-py can report a disconnect during WATCH as WatchError.
                if isinstance(exc.__cause__ or exc.__context__, (RedisError, OSError)):
                    raise StoreUnavailable() from exc
                self.check()
                raise VersionConflict() from exc
            except (RedisError, OSError) as exc:
                raise StoreUnavailable() from exc

    @staticmethod
    def _replay(raw, request, fingerprint, version, identity):
        try:
            entry = json.loads(raw)
            status, payload = entry["status"], entry["body"]
            stored = TurnResponse.model_validate_json(payload)
            if (type(status) is not int or status != 200 or not isinstance(payload, str)
                    or stored.conversation_id != request.conversation_id or stored.turn_id != request.turn_id
                    or stored.version > version or not re.fullmatch("[0-9a-f]{64}", entry["hash"])
                    or entry["checksum"] != digest([identity, entry["hash"], status, payload])):
                raise ValueError()
            if entry["hash"] != fingerprint:
                raise TurnConflict("IDEMPOTENCY_KEY_REUSED")
            return status, payload
        except (KeyError, ValueError, TypeError, AttributeError, RecursionError) as exc:
            raise InvalidContext("Invalid committed response") from exc

    def _snapshot(self, keys):
        with self.client.pipeline(transaction=True) as reads:
            for key in keys:
                reads.get(key)
            return reads.execute()

    def execute_turn(self, owner, request, process):
        context_key = "tuturin:context:" + request.conversation_id
        lock_key = "tuturin:lease:" + request.conversation_id
        identity = digest([owner, request.conversation_id, str(request.turn_id)])
        replay_key = "tuturin:reply:" + identity
        fingerprint = digest([request.question, request.expected_version])
        value = encode_context([identity, fingerprint, uuid4().hex]).encode()
        lease = ConversationLease(self.client, lock_key, value, self.lease_seconds)
        try:
            while True:
                with self.client.pipeline() as tx:
                    tx.watch(context_key, replay_key, lock_key)
                    # Read one consistent snapshot, including ownership before replay.
                    raw, replay, busy = self._snapshot((context_key, replay_key, lock_key))
                    version, context = self._decode(raw, owner)
                    if replay is not None:
                        return self._replay(replay, request, fingerprint, version, identity)
                    if busy is not None:
                        current_id, current_hash, _ = json.loads(busy)
                        if current_id == identity and current_hash != fingerprint:
                            raise TurnConflict("IDEMPOTENCY_KEY_REUSED")
                        raise TurnConflict("TURN_IN_PROGRESS")
                    if version != request.expected_version:
                        raise VersionConflict()
                    tx.multi()
                    tx.set(lock_key, value, ex=self.lease_seconds)
                    try:
                        tx.execute()
                        break
                    except WatchError as exc:
                        if isinstance(exc.__context__, (RedisError, OSError)):
                            raise StoreUnavailable() from exc
                        # Another request won admission or committed: inspect its state.
            with lease:
                payload = process(context, version + 1)
                record = encode_context(dict(owner=owner, version=version + 1, context=context))
                reply = encode_context(dict(hash=fingerprint, status=200, body=payload,
                                            checksum=digest([identity, fingerprint, 200, payload])))
                lease.finish()
                with self.client.pipeline() as tx:
                    tx.watch(lock_key, context_key, replay_key)
                    latest, existing, token = self._snapshot((context_key, replay_key, lock_key))
                    if token != value or latest != raw or existing is not None:
                        raise VersionConflict()
                    tx.multi()
                    tx.set(context_key, record, ex=self.ttl)
                    tx.set(replay_key, reply, ex=self.replay_ttl)
                    tx.delete(lock_key)
                    tx.execute()
                return 200, payload
        except WatchError as exc:
            watch_conflict(exc)
        except (RedisError, OSError) as exc:
            raise StoreUnavailable() from exc
