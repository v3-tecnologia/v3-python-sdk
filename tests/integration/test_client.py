import asyncio
import json

import httpx
import pytest

from conftest import ACCEPTED, TOKEN_OK, FakeApi, Reply, make_client
from v3_sdk import Failure, Success, V3Client, V3Config, V3Environment, ValidationErrors
from v3_sdk.api.orders import Reboot, RequestVideo

START = "2026-01-15T12:00:00Z"
END = "2026-01-15T12:01:00Z"


async def test_full_flow() -> None:
    api = FakeApi()
    device = make_client(api).device("dev-1")

    invalid = RequestVideo.build(cam="2", start=START, end=END)
    assert isinstance(invalid, ValidationErrors)
    assert api.requests == []

    video = RequestVideo(cam="0", start=START, end=END)
    sent = await device.orders.apply(video, correlation_id="req-1")
    assert isinstance(sent, Success)
    assert (sent.value.id, sent.value.status) == ("01J", "PENDING")

    login, order = api.requests
    assert login.url == "https://acme.v3sandbox.com/v1/auth/token"
    assert dict(httpx.QueryParams(login.content.decode()))["client_id"] == "acme"
    assert order.url == "https://acme.v3sandbox.com/v1/devices/dev-1/orders"
    assert order.headers["Authorization"] == "Bearer tok"
    assert json.loads(order.content) == {
        "orders": [
            {
                "type": "REQUEST_VIDEO",
                "parameters": [{"cam": "0", "start": START, "end": END}],
                "correlation_id": "req-1",
            }
        ]
    }

    api.replies["api"] = httpx.Response(200, json={"id": "01J", "status": "DONE"})
    status = await device.orders.get("01J")
    assert isinstance(status, Success)
    assert status.value.status == "DONE"
    assert api.requests[-1].url.path == "/v1/devices/dev-1/orders/01J"

    api.replies["api"] = httpx.Response(400, text="device offline")
    failed = await device.orders.apply(Reboot())
    assert failed == Failure("HTTP 400: device offline")
    assert api.paths().count("/v1/auth/token") == 1


@pytest.mark.parametrize("status", [401, 403, 500])
async def test_rejected_token_is_invalidated_only_for_401(status: int) -> None:
    api = FakeApi(api=httpx.Response(status, text="rejected"))
    device = make_client(api).device("dev-1")

    assert await device.orders.apply(Reboot()) == Failure(f"HTTP {status}: rejected")
    assert api.paths() == ["/v1/auth/token", "/v1/devices/dev-1/orders"]

    api.replies["token"] = httpx.Response(
        200, json={"access_token": "new", "expires_in": 300}
    )
    api.replies["api"] = ACCEPTED
    assert isinstance(await device.orders.apply(Reboot()), Success)
    assert api.paths().count("/v1/auth/token") == (2 if status == 401 else 1)
    expected_token = "new" if status == 401 else "tok"
    assert api.requests[-1].headers["Authorization"].split() == [
        "Bearer",
        expected_token,
    ]


async def test_delayed_401_does_not_invalidate_new_token() -> None:
    started = asyncio.Event()
    release = asyncio.Event()
    tokens = 0
    orders = 0

    async def respond(request: httpx.Request) -> httpx.Response:
        nonlocal tokens, orders
        if request.url.path == "/v1/auth/token":
            tokens += 1
            token = "old" if tokens == 1 else "new"
            return httpx.Response(200, json={"access_token": token, "expires_in": 300})
        orders += 1
        if orders == 1:
            started.set()
            await release.wait()
            return httpx.Response(401, text="rejected")
        if orders == 2:
            return httpx.Response(401, text="rejected")
        assert request.headers["Authorization"].split() == ["Bearer", "new"]
        return ACCEPTED

    async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as raw:
        device = V3Client(
            V3Config("acme", "secret", V3Environment.SANDBOX), http_client=raw
        ).device("dev-1")
        delayed = asyncio.create_task(device.orders.apply(Reboot()))
        await started.wait()
        assert await device.orders.apply(Reboot()) == Failure("HTTP 401: rejected")
        assert isinstance(await device.orders.apply(Reboot()), Success)
        release.set()
        assert await delayed == Failure("HTTP 401: rejected")
        assert isinstance(await device.orders.apply(Reboot()), Success)
        assert tokens == 2
        assert orders == 4


@pytest.mark.parametrize(
    ("token", "reply", "message"),
    [
        (httpx.Response(401), ACCEPTED, "Authentication failed: HTTP 401"),
        (httpx.ConnectError("no route"), ACCEPTED, "Token refresh failed: no route"),
        (TOKEN_OK, httpx.ReadTimeout("timed out"), "Request timed out: ReadTimeout"),
        (TOKEN_OK, httpx.ReadTimeout(""), "Request timed out: ReadTimeout"),
    ],
    ids=["login-rejected", "no-internet", "timeout", "timeout-no-msg"],
)
async def test_full_flow_errors(
    token: Reply,
    reply: Reply,
    message: str,
) -> None:
    api = FakeApi(token, reply)
    device = make_client(api).device("dev-1")

    result = await device.orders.apply(Reboot())

    assert result == Failure(message)
    if token is not TOKEN_OK:
        assert api.paths() == ["/v1/auth/token"]
