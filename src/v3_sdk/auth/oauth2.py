from __future__ import annotations

import asyncio

import httpx
from pydantic import ValidationError

from v3_sdk.auth.credentials import TokenResponse
from v3_sdk.core.config import V3Config
from v3_sdk.core.result import Failure, Result, Success

TOKEN_PATH = "/v1/auth/token"
DEFAULT_SCOPE = "api:read api:write"


class OAuth2Authenticator:
    def __init__(
        self,
        client_id: str,
        client_secret: str,
        token_url: str,
        *,
        scope: str = DEFAULT_SCOPE,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        self._client_id = client_id
        self._client_secret = client_secret
        self._token_url = token_url
        self._scope = scope
        self._http_client = http_client
        self._token: TokenResponse | None = None
        self._lock = asyncio.Lock()

    @classmethod
    def from_config(
        cls, config: V3Config, *, http_client: httpx.AsyncClient | None = None
    ) -> OAuth2Authenticator:
        return cls(
            client_id=config.tenant,
            client_secret=config.secret,
            token_url=config.base_url + TOKEN_PATH,
            http_client=http_client,
        )

    async def get_access_token(self) -> Result[str]:
        if self._token is not None and not self._token.is_expired():
            return Success(self._token.access_token)
        async with self._lock:
            if self._token is not None and not self._token.is_expired():
                return Success(self._token.access_token)
            return await self._fetch_token()

    async def refresh_token(self) -> Result[str]:
        async with self._lock:
            return await self._fetch_token()

    async def _fetch_token(self) -> Result[str]:
        try:
            response = await self._post_form()
            if not response.is_success:
                return Failure(f"Authentication failed: HTTP {response.status_code}")
            token = TokenResponse.model_validate_json(response.content)
        except httpx.HTTPError as exc:
            return Failure(f"Token refresh failed: {exc}")
        except ValidationError:
            return Failure("Invalid token response")

        self._token = token
        return Success(token.access_token)

    async def _post_form(self) -> httpx.Response:
        form = {
            "grant_type": "client_credentials",
            "client_id": self._client_id,
            "client_secret": self._client_secret,
            "scope": self._scope,
        }
        if self._http_client is not None:
            return await self._http_client.post(self._token_url, data=form)
        async with httpx.AsyncClient() as client:
            return await client.post(self._token_url, data=form)
