"""Conversation-scoped lease. Every mutation checks the unique lease value."""
from threading import Event, Thread

from redis.exceptions import RedisError, WatchError


class TurnConflict(Exception):
    def __init__(self, code):
        self.code = code


class StoreUnavailable(Exception):
    pass


def watch_conflict(exc):
    if isinstance(exc.__cause__ or exc.__context__, (RedisError, OSError)):
        raise StoreUnavailable() from exc
    raise TurnConflict("VERSION_CONFLICT") from exc


class ConversationLease:
    def __init__(self, client, key, value, seconds):
        self.client = client
        self.key = key
        self.value = value
        self.seconds = seconds
        self.stop = Event()
        self.failure = None
        self.thread = Thread(target=self._heartbeat, daemon=True)

    def _change(self, *, renew):
        with self.client.pipeline() as tx:
            tx.watch(self.key)
            if tx.get(self.key) != self.value:
                return False
            tx.multi()
            if renew:
                tx.expire(self.key, self.seconds)
            else:
                tx.delete(self.key)
            tx.execute()
            return True

    def _heartbeat(self):
        try:
            while not self.stop.wait(self.seconds / 3):
                if not self._change(renew=True):
                    raise TurnConflict("VERSION_CONFLICT")
        except Exception as exc:
            self.failure = exc

    def finish(self):
        self.stop.set()
        self.thread.join()
        if self.failure:
            raise self.failure

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *exc):
        self.stop.set()
        self.thread.join()
        try:
            self._change(renew=False)
        except (RedisError, OSError):
            # Cleanup is best effort. Expiry frees an abandoned lease.
            pass
