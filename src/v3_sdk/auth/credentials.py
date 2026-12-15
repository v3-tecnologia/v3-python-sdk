from __future__ import annotations

import time

from pydantic import BaseModel, ConfigDict, Field

EXPIRY_MARGIN_SECONDS = 10


class TokenResponse(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)

    access_token: str = Field(repr=False)
    token_type: str = "Bearer"
    expires_in: int | None = None
    exp: int | None = None
    scope: str | None = None
    received_at: float = Field(default_factory=time.time, exclude=True)

    def is_expired(self, now: float | None = None) -> bool:
        current = time.time() if now is None else now
        if self.exp is not None:
            return self.exp - current < EXPIRY_MARGIN_SECONDS
        if self.expires_in is not None:
            return self.received_at + self.expires_in - current < EXPIRY_MARGIN_SECONDS
        return True
