from datetime import datetime
from typing import Annotated

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
)

from app.schemas.validators import check_password_too_long


class UserCreate(BaseModel):
    email: EmailStr = Field(max_length=255)
    full_name: str | None = Field(default=None, max_length=255)
    password: Annotated[
        str,
        AfterValidator(check_password_too_long),
    ] = Field(min_length=8)


class UserRead(BaseModel):
    id: int
    email: EmailStr
    full_name: str | None
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserAuthenticate(BaseModel):
    email: EmailStr
    password: Annotated[
        str,
        AfterValidator(check_password_too_long),
    ] = Field(min_length=8)
