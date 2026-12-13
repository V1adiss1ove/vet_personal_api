from typing import Annotated

from fastapi import APIRouter, Cookie, HTTPException, Response, status

from app.api.cookies import clear_refresh_cookie, set_refresh_cookie
from app.api.deps import SessionDep
from app.core.security import encode_token
from app.schemas.token import TokenResponse
from app.schemas.user import UserAuthenticate, UserCreate, UserRead
from app.services import auth as service_auth
from app.services import user as service_user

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
    raw = await service_auth.issue_family(session=session, user_id=user.id)
    set_refresh_cookie(response=response, raw=raw)

    return TokenResponse(access_token=encode_token(user.id))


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
        user_id, raw = await service_auth.rotate(session=session, raw=refresh_token)
    except HTTPException:
        clear_refresh_cookie(response=response)
        raise

    set_refresh_cookie(response=response, raw=raw)

    return TokenResponse(access_token=encode_token(user_id=user_id))
