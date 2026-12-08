from unittest.mock import Mock
import fakeredis
import pytest

from tests.api_test_client import api_client
from tests.test_http_api import post
from tests.test_kg_rag_routing import application


def test_bound_owner_survives_app_restart():
    server = fakeredis.FakeServer()
    resources = Mock(pipeline=application()[0])
    factory = Mock(return_value=resources)
    with api_client(factory, server=server) as first:
        assert post(first, "reset").status_code == 200
    with api_client(factory, server=server) as second:
        second.headers["X-TuturIn-User-ID"] = "user-B"
        for version in (0, 1):
            denied = post(second, "reset", version=version)
            assert denied.status_code == 409
            assert denied.json() == {"detail": {"code": "VERSION_CONFLICT"}}
        assert post(second, "reset", chat="other").json()["version"] == 1
        second.headers["X-TuturIn-User-ID"] = "user-A"
        assert post(second, "reset", version=1).json()["version"] == 2


@pytest.mark.parametrize("extra", [{"user_context": {"owner": "B"}}, {"user_id": "B"}, {"owner_id": "B"}])
def test_body_cannot_supply_owner_or_state(extra):
    factory = Mock()
    with api_client(factory) as client:
        assert post(client, "reset", **extra).status_code == 422
        factory.assert_not_called()
