import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from fastapi import HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import create_refresh_token, encode_token, hash_token
from app.models.refresh_token import RefreshToken


class InvalidRefreshError(Exception):
    pass


class RefreshReuseError(Exception):
    pass


@dataclass
class TokenPair:
    access_token: str
    refresh_raw: str
    refresh_expires_at: datetime


async def issue_family(session: AsyncSession, user_id: int) -> TokenPair:
    """Login: add new refresh token with family id"""
    raw = create_refresh_token()
    expire = datetime.now(UTC) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    session.add(
        RefreshToken(
            user_id=user_id,
            family_id=uuid.uuid4(),
            token_hash=hash_token(raw),
            expires_at=expire,
        )
    )
    await session.commit()

    return TokenPair(
        access_token=encode_token(user_id),
        refresh_raw=raw,
        refresh_expires_at=expire,
    )


async def rotate(session: AsyncSession, raw: str) -> TokenPair:
    now = datetime.now(UTC)
    result = await session.execute(
        select(RefreshToken)
        .where(RefreshToken.token_hash == hash_token(raw))
        .with_for_update()
    )
    token = result.scalar_one_or_none()

    if token is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
        )

    if token.revoked_at is not None:
        await session.execute(
            update(RefreshToken)
            .where(
                RefreshToken.family_id == token.family_id,
                RefreshToken.revoked_at.is_(None),
            )
            .values(revoked_at=now)
        )
        await session.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token reuse detected",
        )
    if token.expires_at <= now:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token expired",
        )
    token.revoked_at = now
    new_raw = create_refresh_token()

    session.add(
        RefreshToken(
            user_id=token.user_id,
            family_id=token.family_id,
            token_hash=hash_token(new_raw),
            expires_at=token.expires_at,
        )
    )
    await session.commit()

    return TokenPair(
        access_token=encode_token(token.user_id),
        refresh_raw=new_raw,
        refresh_expires_at=token.expires_at,
    )


async def revoke_token(session: AsyncSession, raw: str) -> None:
    now = datetime.now(UTC)
    result = await session.execute(
        select(RefreshToken.family_id).where(RefreshToken.token_hash == hash_token(raw))
    )
    family_id = result.scalar_one_or_none()
    if family_id is None:
        return

    await session.execute(
        update(RefreshToken)
        .where(
            RefreshToken.family_id == family_id,
            RefreshToken.revoked_at.is_(None),
        )
        .values(revoked_at=now)
    )
    await session.commit()


async def revoke_all_user_tokens(session: AsyncSession, user_id: int) -> None:
    await session.execute(
        update(RefreshToken)
        .where(
            RefreshToken.user_id == user_id,
            RefreshToken.revoked_at.is_(None),
        )
        .values(revoked_at=datetime.now(UTC))
    )
    await session.commit()
