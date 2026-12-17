import asyncio

import httpx
import pytest

from conftest import FakeApi
from v3_sdk import Failure, Success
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


@pytest.mark.parametrize("expired", [False, True])
async def test_concurrent_calls_share_token_refresh(expired: bool) -> None:
    started = asyncio.Event()
    release = asyncio.Event()
    requests = 0

    async def token_response(request: httpx.Request) -> httpx.Response:
        nonlocal requests
        requests += 1
        started.set()
        await release.wait()
        return httpx.Response(200, json={"access_token": "new", "expires_in": 300})

    async with httpx.AsyncClient(transport=httpx.MockTransport(token_response)) as raw:
        auth = OAuth2Authenticator("acme", "secret", "https://x/v1/auth/token", raw)
        if expired:
            auth._token = TokenResponse(access_token="old", expires_in=0)

        first = asyncio.create_task(auth.get_access_token())
        await started.wait()
        others = [asyncio.create_task(auth.get_access_token()) for _ in range(4)]
        await asyncio.sleep(0)
        release.set()

        assert await asyncio.gather(first, *others) == [Success("new")] * 5
        assert requests == 1


async def test_failed_token_refresh_can_be_retried() -> None:
    api = FakeApi(token=httpx.Response(500))
    async with httpx.AsyncClient(transport=httpx.MockTransport(api)) as raw:
        auth = OAuth2Authenticator("acme", "secret", "https://x/v1/auth/token", raw)

        assert await auth.get_access_token() == Failure(
            "Authentication failed: HTTP 500"
        )
        api.replies["token"] = httpx.Response(
            200, json={"access_token": "new", "expires_in": 300}
        )
        assert await auth.get_access_token() == Success("new")
        assert len(api.requests) == 2


async def test_concurrent_calls_share_failed_refresh() -> None:
    started = asyncio.Event()
    release = asyncio.Event()
    requests = 0

    async def token_response(request: httpx.Request) -> httpx.Response:
        nonlocal requests
        requests += 1
        started.set()
        await release.wait()
        return httpx.Response(500)

    async with httpx.AsyncClient(transport=httpx.MockTransport(token_response)) as raw:
        auth = OAuth2Authenticator("acme", "secret", "https://x/v1/auth/token", raw)

        first = asyncio.create_task(auth.get_access_token())
        await started.wait()
        others = [asyncio.create_task(auth.get_access_token()) for _ in range(4)]
        await asyncio.sleep(0)
        release.set()

        failure = Failure("Authentication failed: HTTP 500")
        assert await asyncio.gather(first, *others) == [failure] * 5
        assert requests == 1
