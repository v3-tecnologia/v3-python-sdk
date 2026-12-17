from __future__ import annotations

from typing import Any, Protocol, TypeVar

from v3_sdk.core.result import Result

T = TypeVar("T")


class AccessTokenProvider(Protocol):
    async def get_access_token(self) -> Result[str]: ...

    def invalidate_token(self, token: str) -> None: ...


class HttpClient(Protocol):
    async def get(self, path: str, response_type: type[T]) -> Result[T]: ...

    async def post(self, path: str, response_type: type[T], body: Any) -> Result[T]: ...
