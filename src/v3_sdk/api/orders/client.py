from __future__ import annotations

from collections.abc import Sequence
from urllib.parse import quote

from v3_sdk.api.orders.models import Order, OrderCommand, OrdersResponse
from v3_sdk.core.result import Result, ValidationErrors
from v3_sdk.http.client import HttpClient


class OrdersApi:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    async def create(
        self,
        device_id: str,
        *commands: OrderCommand,
        correlation_id: str | None = None,
    ) -> Result[OrdersResponse]:
        if not device_id.strip():
            return ValidationErrors(("device_id is required",))
        if device_id in {".", ".."}:
            return ValidationErrors(("device_id must not be a dot segment",))
        path = f"/v1/devices/{quote(device_id, safe='')}/orders"
        return await self._send(path, commands, correlation_id)

    async def create_for_fleet(
        self,
        fleet_id: str,
        *commands: OrderCommand,
        correlation_id: str | None = None,
    ) -> Result[OrdersResponse]:
        if not fleet_id.strip():
            return ValidationErrors(("fleet_id is required",))
        if fleet_id in {".", ".."}:
            return ValidationErrors(("fleet_id must not be a dot segment",))
        path = f"/v1/fleets/{quote(fleet_id, safe='')}/orders"
        return await self._send(path, commands, correlation_id)

    async def get(self, device_id: str, order_id: str) -> Result[Order]:
        if not device_id.strip() or not order_id.strip():
            return ValidationErrors(("device_id and order_id are required",))
        if device_id in {".", ".."} or order_id in {".", ".."}:
            return ValidationErrors(
                ("device_id and order_id must not be dot segments",)
            )
        path = (
            f"/v1/devices/{quote(device_id, safe='')}/orders/{quote(order_id, safe='')}"
        )
        return await self._http.get(path, Order)

    async def _send(
        self,
        path: str,
        commands: Sequence[OrderCommand],
        correlation_id: str | None,
    ) -> Result[OrdersResponse]:
        if not commands:
            return ValidationErrors(("at least one order is required",))
        body = {"orders": [c.to_order(correlation_id) for c in commands]}
        return await self._http.post(path, OrdersResponse, body)
