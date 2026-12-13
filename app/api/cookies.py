from fastapi import Response

from app.core.config import settings

COOKIE = "refresh_token"


def set_refresh_cookie(response: Response, raw: str) -> None:
    response.set_cookie(
        key=COOKIE,
        value=raw,
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
        httponly=True,
        secure=True,
        samesite="strict",
        path="/auth",
    )


def clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(
        key=COOKIE,
        path="/auth",
        secure=True,
        samesite="strict",
    )
