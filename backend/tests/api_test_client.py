"""HTTP test harness with one fake Redis server shared across optional app restarts."""
from contextlib import contextmanager
from unittest.mock import patch

import fakeredis
from fastapi.testclient import TestClient

from api.app import create_app
from api.redis_context_store import RedisContextStore

TOKEN = "test-only-service-token"


@contextmanager
def api_client(*args, token=TOKEN, server=None, **kwargs):
    server = server or fakeredis.FakeServer()

    def create_store():
        return RedisContextStore(fakeredis.FakeRedis(server=server), 300)

    with patch.dict("os.environ", {"TUTURIN_SERVICE_TOKEN": token}):
        app = create_app(*args, store_factory=create_store, **kwargs)
        with TestClient(app, headers={"Authorization": f"Bearer {TOKEN}", "X-TuturIn-User-ID": "user-A"}) as client:
            yield client
