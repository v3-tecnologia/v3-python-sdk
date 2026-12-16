from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import Enum

from v3_sdk.core.exceptions import ConfigurationError

ENV_TENANT = "V3_TENANT"
ENV_SECRET = "V3_SECRET"
ENV_ENVIRONMENT = "V3_ENVIRONMENT"


class V3Environment(Enum):
    PRODUCTION = ".v3control.com"
    SANDBOX = ".v3sandbox.com"
    DEVELOPMENT = "localhost:8080"

    def build_base_url(self, tenant: str) -> str:
        if self is V3Environment.DEVELOPMENT:
            return f"http://{self.value}"
        tenant = tenant.strip()
        if (
            not tenant
            or len(tenant) > 63
            or tenant.startswith("-")
            or tenant.endswith("-")
            or not all(c.isascii() and (c.isalnum() or c == "-") for c in tenant)
        ):
            raise ConfigurationError("tenant must be a valid DNS label")
        return f"https://{tenant}{self.value}"

    @classmethod
    def from_string(cls, name: str | None) -> V3Environment:
        if not name:
            return cls.SANDBOX
        try:
            return cls[name.strip().upper()]
        except KeyError as exc:
            raise ConfigurationError(f"unknown environment: {name!r}") from exc


@dataclass(frozen=True)
class V3Config:
    tenant: str
    secret: str = field(repr=False)
    environment: V3Environment = V3Environment.SANDBOX

    @property
    def base_url(self) -> str:
        return self.environment.build_base_url(self.tenant)

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> V3Config:
        source = os.environ if env is None else env
        tenant = source.get(ENV_TENANT, "").strip()
        secret = source.get(ENV_SECRET, "").strip()
        missing = [
            name
            for name, value in ((ENV_TENANT, tenant), (ENV_SECRET, secret))
            if not value
        ]
        if missing:
            raise ConfigurationError(
                f"missing required environment variables: {', '.join(missing)}"
            )
        return cls(
            tenant=tenant,
            secret=secret,
            environment=V3Environment.from_string(source.get(ENV_ENVIRONMENT)),
        )
