"""Internal API key verification dependency (BR-AUTH-006)."""

import hmac
from fastapi import Depends, Header, HTTPException, status

from app.core.config import Settings, get_settings


def verify_internal_key(
    x_internal_key: str | None = Header(default=None, alias="X-Internal-Key"),
    settings: Settings = Depends(get_settings),
) -> str:
    """Validate that the caller supplies a matching X-Internal-Key header."""
    if not x_internal_key or not hmac.compare_digest(
        x_internal_key.encode("utf-8"),
        settings.internal_api_key.encode("utf-8"),
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "code": "ERR_AUTH_INVALID_INTERNAL_KEY",
                "message": "Invalid or missing X-Internal-Key header.",
            },
        )
    return x_internal_key
