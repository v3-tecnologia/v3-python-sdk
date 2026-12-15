import httpx
import pytest

from conftest import FakeApi
from v3_sdk import Success
from v3_sdk.auth import OAuth2Authenticator, TokenResponse


@pytest.mark.parametrize(
    ("token", "expired"),
    [
        ({"expires_in": 300}, False),
        ({"expires_in": 5}, True),
        ({"exp": 1_300}, False),
        ({}, True),
    ],
)
def test_token_expiry(token: dict[str, int], expired: bool) -> None:
    response = TokenResponse.model_validate(
        {"access_token": "t", "received_at": 1_000, **token}
    )

    assert response.is_expired(now=1_000) is expired


async def test_login_once_and_reuse_token() -> None:
    api = FakeApi()
    raw = httpx.AsyncClient(transport=httpx.MockTransport(api))
    auth = OAuth2Authenticator("acme", "s3cr3t", "https://x/v1/auth/token", raw)

    assert await auth.get_access_token() == Success("tok")
    assert await auth.get_access_token() == Success("tok")

    assert len(api.requests) == 1
    assert dict(httpx.QueryParams(api.requests[0].content.decode())) == {
        "grant_type": "client_credentials",
        "client_id": "acme",
        "client_secret": "s3cr3t",
        "scope": "api:read api:write",
    }
