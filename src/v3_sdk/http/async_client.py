from __future__ import annotations

from typing import Any, Protocol, TypeVar

import httpx
from pydantic import BaseModel, TypeAdapter, ValidationError

from v3_sdk.core.result import Failure, Result, Success

T = TypeVar("T")


class AccessTokenProvider(Protocol):
    async def get_access_token(self) -> Result[str]: ...


class AsyncHttpClient:
    def __init__(
        self,
        base_url: str,
        token_provider: AccessTokenProvider,
        http_client: httpx.AsyncClient,
    ) -> None:
        self._token_provider = token_provider
        self._client = http_client
        self._base_url = base_url.rstrip("/")

    async def request(
        self,
        method: str,
        path: str,
        response_type: type[T],
        *,
        body: Any = None,
    ) -> Result[T]:
        token_result = await self._token_provider.get_access_token()
        if not isinstance(token_result, Success):
            return token_result

        headers = {
            "Authorization": f"Bearer {token_result.value}",
            "Accept": "application/json",
        }
        try:
            response = await self._client.request(
                method.upper(),
                self._base_url + path,
                headers=headers,
                json=_to_json(body),
            )
            if not response.is_success:
                return Failure(f"HTTP {response.status_code}: {response.text}")
            value = TypeAdapter(response_type).validate_json(response.content)
        except httpx.HTTPError as exc:
            return Failure(f"Request failed: {exc}")
        except ValidationError:
            return Failure("Invalid response body")

        return Success(value)

    async def get(self, path: str, response_type: type[T]) -> Result[T]:
        return await self.request("GET", path, response_type)

    async def post(self, path: str, response_type: type[T], body: Any) -> Result[T]:
        return await self.request("POST", path, response_type, body=body)

    async def put(self, path: str, response_type: type[T], body: Any) -> Result[T]:
        return await self.request("PUT", path, response_type, body=body)

    async def delete(self, path: str, response_type: type[T]) -> Result[T]:
        return await self.request("DELETE", path, response_type)


def _to_json(body: Any) -> Any:
    if isinstance(body, BaseModel):
        return body.model_dump(mode="json", by_alias=True, exclude_none=True)
    return body
