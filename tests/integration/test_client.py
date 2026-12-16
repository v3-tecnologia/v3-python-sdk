import json

import httpx
import pytest

from conftest import ACCEPTED, TOKEN_OK, FakeApi, Reply, make_client
from v3_sdk import Failure, Success, ValidationErrors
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


@pytest.mark.parametrize(
    ("token", "reply", "message"),
    [
        (httpx.Response(401), ACCEPTED, "Authentication failed: HTTP 401"),
        (httpx.ConnectError("no route"), ACCEPTED, "Token refresh failed: no route"),
        (TOKEN_OK, httpx.ReadTimeout("timed out"), "Request timed out: ReadTimeout"),
        (TOKEN_OK, httpx.ReadTimeout(""), "Request timed out: ReadTimeout"),
    ],
    ids=["login-recusado", "sem-internet", "timeout", "timeout-sem-msg"],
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
