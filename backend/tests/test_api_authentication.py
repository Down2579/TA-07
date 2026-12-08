from unittest.mock import Mock
import pytest
from tests.api_test_client import TOKEN, api_client
from tests.test_http_api import post


@pytest.mark.parametrize("header", [None, "Bearer private-wrong", "Basic private-wrong"])
def test_authentication_rejected_before_pipeline(header, caplog):
    factory = Mock()
    with api_client(factory) as client:
        del client.headers["authorization"]
        if header:
            client.headers["authorization"] = header
        response = post(client, "reset")
        assert response.status_code == 401
        for secret in (TOKEN, "private-wrong"):
            assert secret not in response.text + caplog.text
        factory.assert_not_called()


def test_missing_server_token_fails_closed():
    factory = Mock()
    with api_client(factory, token="") as client:
        assert post(client, "reset").status_code == 503
        assert client.get("/health/ready").status_code == 503
        assert client.get("/health/live").status_code == 200
        factory.assert_not_called()


@pytest.mark.parametrize("owner", ["", "user:A", "x" * 129])
def test_invalid_owner(owner):
    factory = Mock()
    with api_client(factory) as client:
        client.headers["X-TuturIn-User-ID"] = owner
        assert post(client, "reset").status_code == 422
        factory.assert_not_called()
