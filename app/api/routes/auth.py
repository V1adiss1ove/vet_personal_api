from typing import Annotated

from fastapi import APIRouter, Cookie, HTTPException, Response, status
from fastapi.responses import JSONResponse

from app.api.cookies import clear_refresh_cookie, set_refresh_cookie
from app.api.deps import CurrentUser, SessionDep
from app.schemas.token import TokenResponse
from app.schemas.user import UserAuthenticate, UserCreate, UserRead
from app.services import auth as service_auth
from app.services import user as service_user
from app.services.auth import InvalidRefreshError, RefreshReuseError

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register(
    session: SessionDep,
    user_reg: UserCreate,
):
    return await service_user.register_user(session=session, user_reg=user_reg)


@router.post("/login", response_model=TokenResponse)
async def login(
    session: SessionDep,
    user_auth: UserAuthenticate,
    response: Response,
):
    user = await service_user.authenticate(session=session, user_auth=user_auth)
    token_pair = await service_auth.issue_family(session=session, user_id=user.id)

    set_refresh_cookie(
        response=response,
        raw=token_pair.refresh_raw,
        absolute_expires_at=token_pair.refresh_expires_at,
    )

    return TokenResponse(access_token=token_pair.access_token)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(
    session: SessionDep,
    response: Response,
    refresh_token: Annotated[str | None, Cookie()] = None,
):
    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token missing",
        )
    try:
        token_pair = await service_auth.rotate(session=session, raw=refresh_token)
    except RefreshReuseError:
        err_response = JSONResponse(
            {"detail": "Token reuse detected"},
            status.HTTP_401_UNAUTHORIZED,
        )
        clear_refresh_cookie(err_response)
        return err_response
    except InvalidRefreshError:
        err_response = JSONResponse(
            {"detail": "Invalid refresh token"},
            status.HTTP_401_UNAUTHORIZED,
        )
        clear_refresh_cookie(err_response)
        return err_response

    set_refresh_cookie(
        response=response,
        raw=token_pair.refresh_raw,
        absolute_expires_at=token_pair.refresh_expires_at,
    )

    return TokenResponse(access_token=token_pair.access_token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    session: SessionDep,
    response: Response,
    refresh_token: Annotated[str | None, Cookie()] = None,
):
    if refresh_token:
        await service_auth.revoke_token(session=session, raw=refresh_token)

    clear_refresh_cookie(response=response)


@router.post("/logout-all", status_code=status.HTTP_204_NO_CONTENT)
async def logout_all(
    session: SessionDep,
    response: Response,
    current_user: CurrentUser,
):
    await service_auth.revoke_all_user_tokens(session=session, user_id=current_user.id)
    clear_refresh_cookie(response=response)
