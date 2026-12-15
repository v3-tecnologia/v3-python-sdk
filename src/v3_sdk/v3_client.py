from __future__ import annotations

from collections.abc import Mapping
from types import TracebackType

import httpx

from v3_sdk.api.orders.client import OrdersApi
from v3_sdk.api.orders.models import Order, OrderCommand, OrdersResponse
from v3_sdk.auth.oauth2 import OAuth2Authenticator
from v3_sdk.core.config import V3Config, V3Environment
from v3_sdk.core.result import Result
from v3_sdk.http.async_client import AsyncHttpClient

DEFAULT_TIMEOUT_SECONDS = 30.0


class DeviceOrders:
    def __init__(self, orders: OrdersApi, device_id: str) -> None:
        self._orders = orders
        self._device_id = device_id

    async def apply(
        self, *commands: OrderCommand, correlation_id: str | None = None
    ) -> Result[OrdersResponse]:
        return await self._orders.create(
            self._device_id, *commands, correlation_id=correlation_id
        )

    async def get(self, order_id: str) -> Result[Order]:
        return await self._orders.get(self._device_id, order_id)


class Device:
    def __init__(self, orders: OrdersApi, device_id: str) -> None:
        self.id = device_id
        self.orders = DeviceOrders(orders, device_id)


class V3Client:
    def __init__(
        self,
        config: V3Config,
        *,
        timeout: float = DEFAULT_TIMEOUT_SECONDS,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        self.config = config
        self._owns_client = http_client is None
        self._raw = http_client or httpx.AsyncClient(timeout=timeout)
        auth = OAuth2Authenticator.from_config(config, http_client=self._raw)
        self.orders = OrdersApi(AsyncHttpClient(config.base_url, auth, self._raw))

    def device(self, device_id: str) -> Device:
        return Device(self.orders, device_id)

    async def aclose(self) -> None:
        if self._owns_client:
            await self._raw.aclose()

    async def __aenter__(self) -> V3Client:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        await self.aclose()


class V3ClientFactory:
    @staticmethod
    def create(
        tenant: str,
        secret: str,
        environment: V3Environment = V3Environment.PRODUCTION,
        *,
        timeout: float = DEFAULT_TIMEOUT_SECONDS,
    ) -> V3Client:
        config = V3Config(tenant=tenant, secret=secret, environment=environment)
        return V3Client(config, timeout=timeout)

    @staticmethod
    def from_env(
        env: Mapping[str, str] | None = None,
        *,
        timeout: float = DEFAULT_TIMEOUT_SECONDS,
    ) -> V3Client:
        return V3Client(V3Config.from_env(env), timeout=timeout)
