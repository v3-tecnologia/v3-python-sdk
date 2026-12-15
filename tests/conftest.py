import httpx

from v3_sdk import V3Client, V3Config, V3Environment

TOKEN_OK = httpx.Response(200, json={"access_token": "tok", "expires_in": 300})
ACCEPTED = httpx.Response(
    202, json={"orders": [{"id": "01J", "status": "PENDING", "correlation_id": "c"}]}
)

Reply = httpx.Response | Exception


class FakeApi:
    def __init__(self, token: Reply = TOKEN_OK, api: Reply = ACCEPTED) -> None:
        self.replies = {"token": token, "api": api}
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        key = "token" if request.url.path == "/v1/auth/token" else "api"
        reply = self.replies[key]
        if isinstance(reply, Exception):
            raise reply
        return reply

    def paths(self) -> list[str]:
        return [r.url.path for r in self.requests]


def make_client(api: FakeApi) -> V3Client:
    raw = httpx.AsyncClient(transport=httpx.MockTransport(api))
    return V3Client(V3Config("acme", "s3cr3t", V3Environment.SANDBOX), http_client=raw)
