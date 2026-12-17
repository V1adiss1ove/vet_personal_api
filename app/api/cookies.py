from datetime import UTC, datetime

from fastapi import Response

COOKIE = "refresh_token"


def set_refresh_cookie(
    response: Response,
    raw: str,
    absolute_expires_at: datetime,
) -> None:
    remaining = (absolute_expires_at - datetime.now(UTC)).total_seconds()
    refresh_max_age = max(0, int(remaining))
    response.set_cookie(
        key=COOKIE,
        value=raw,
        max_age=refresh_max_age,
        httponly=True,
        secure=True,
        samesite="strict",
        path="/api/v1/auth",
    )


def clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(
        key=COOKIE,
        path="/api/v1/auth",
        secure=True,
        samesite="strict",
    )
