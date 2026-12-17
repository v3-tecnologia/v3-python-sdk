from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, ClassVar, Literal

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    PositiveInt,
    ValidationError,
    model_validator,
)
from pydantic.alias_generators import to_camel
from typing_extensions import Self

from v3_sdk.core.result import Result, Success, ValidationErrors

Cam = Literal["0", "1"]
ConfigValueType = Literal["boolean", "int", "long", "float", "double", "string", "json"]

MAX_VIDEO_DURATION = timedelta(minutes=3)


class OrderCommand(BaseModel):
    model_config = ConfigDict(frozen=True, populate_by_name=True, extra="forbid")

    order_type: ClassVar[str]

    @classmethod
    def build(cls, **data: Any) -> Result[Self]:
        try:
            return Success(cls(**data))
        except ValidationError as exc:
            return ValidationErrors(
                tuple(
                    f"{'.'.join(str(p) for p in err['loc']) or cls.__name__}: "
                    f"{err['msg']}"
                    for err in exc.errors()
                )
            )

    def to_order(self, correlation_id: str | None = None) -> dict[str, Any]:
        order: dict[str, Any] = {"type": self.order_type}
        parameters = self.model_dump(mode="json", by_alias=True, exclude_none=True)
        if parameters:
            order["parameters"] = [parameters]
        if correlation_id:
            order["correlation_id"] = correlation_id
        return order


class AddWifi(OrderCommand):
    order_type: ClassVar[str] = "ADD_WIFI"

    ssid: str = Field(min_length=1)
    password: str = Field(min_length=1, repr=False)


class DeleteWifi(OrderCommand):
    order_type: ClassVar[str] = "DELETE_WIFI"

    ssid: str = Field(min_length=1)


class DeviceState(OrderCommand):
    order_type: ClassVar[str] = "DEVICE_STATE"


class Reboot(OrderCommand):
    order_type: ClassVar[str] = "REBOOT"


class RequestImage(OrderCommand):
    order_type: ClassVar[str] = "REQUEST_IMAGE"

    cam: Cam
    start: AwareDatetime


class RequestVideo(OrderCommand):
    order_type: ClassVar[str] = "REQUEST_VIDEO"

    cam: Cam
    start: AwareDatetime
    end: AwareDatetime

    @model_validator(mode="after")
    def _check_range(self) -> Self:
        duration_seconds = self.end.timestamp() - self.start.timestamp()
        if duration_seconds <= 0:
            raise ValueError("end must be after start")
        if duration_seconds > MAX_VIDEO_DURATION.total_seconds():
            raise ValueError("video duration cannot exceed 3 minutes")
        return self


class VisionConfig(OrderCommand):
    order_type: ClassVar[str] = "VISION_CONFIG"

    active_face_detect: bool


class Periodic(OrderCommand):
    order_type: ClassVar[str] = "PERIODIC"

    on_message_period_seconds: PositiveInt | None = None
    on_message_first_seconds: PositiveInt | None = None
    off_message_periodic_seconds: PositiveInt | None = None


class DataplanConfig(OrderCommand):
    order_type: ClassVar[str] = "DATAPLAN_CONFIG"

    total_mb: int | None = Field(default=None, ge=0)
    cycle_day: int | None = Field(default=None, ge=1, le=31)
    is_blocked: bool | None = None
    block_reason: str | None = None

    @model_validator(mode="after")
    def _check_rules(self) -> Self:
        if (self.total_mb is None) != (self.cycle_day is None):
            raise ValueError("total_mb and cycle_day must be provided together")
        if self.is_blocked and not self.block_reason:
            raise ValueError("block_reason is required when is_blocked is true")
        if self.is_blocked is False and self.block_reason is not None:
            raise ValueError("block_reason must be omitted when is_blocked is false")
        return self


class ConfigAudio(OrderCommand):
    order_type: ClassVar[str] = "CONFIG_AUDIO"

    enabled: bool | None = None
    global_volume: int | None = Field(default=None, ge=0, le=100, alias="globalVolume")

    @model_validator(mode="after")
    def _check_any(self) -> Self:
        if self.enabled is None and self.global_volume is None:
            raise ValueError("provide enabled and/or global_volume")
        return self


class ConfigAudioEvent(OrderCommand):
    model_config = ConfigDict(alias_generator=to_camel)

    order_type: ClassVar[str] = "CONFIG_AUDIO_EVENT"

    action: str = Field(min_length=1)
    event_name: str | None = None
    event_enabled: bool | None = None
    sound_enabled: bool | None = None
    voice_enabled: bool | None = None
    package_name: str | None = None
    folder_name: str | None = None
    volume: int | None = Field(default=None, ge=0, le=100)
    is_priority: bool | None = None
    tenant: str | None = None
    asset_id: str | None = None
    asset_type: str | None = None
    checksum: str | None = None


class Config(OrderCommand):
    order_type: ClassVar[str] = "CONFIG"

    param_type: ConfigValueType = Field(alias="type")
    module: str = Field(min_length=1)
    key: str = Field(min_length=1)
    value: str


class Internal(Config):
    order_type: ClassVar[str] = "INTERNAL"


class Link(BaseModel):
    rel: str
    href: str


class AcceptedOrder(BaseModel):
    id: str
    status: str
    correlation_id: str = ""
    links: list[Link] = Field(default_factory=list)

    def link(self, rel: str) -> str | None:
        return next((item.href for item in self.links if item.rel == rel), None)


class OrdersResponse(BaseModel):
    orders: list[AcceptedOrder]

    @property
    def id(self) -> str | None:
        return self.orders[0].id if self.orders else None

    @property
    def status(self) -> str | None:
        return self.orders[0].status if self.orders else None

    @property
    def links(self) -> list[Link]:
        return self.orders[0].links if self.orders else []

    def link(self, rel: str) -> str | None:
        return self.orders[0].link(rel) if self.orders else None


class Order(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    id: str
    status: str
    type: str | None = None
    device_id: str | None = None
    correlation_id: str | None = None
    group: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
    deleted_at: datetime | None = None
    source_created_at: datetime | None = None
