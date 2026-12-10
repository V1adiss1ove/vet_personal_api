from datetime import date, datetime
from typing import Annotated

from pydantic import AwareDatetime, BaseModel, BeforeValidator, ConfigDict, Field

from app.models.appointment import ReasonCategory
from app.schemas.validators import reject_none


class AppointmentCreate(BaseModel):
    appointment_date: AwareDatetime
    reason: str | None = Field(default=None, max_length=256)
    reason_category: ReasonCategory | None = None
    anamnesis: str | None = None
    diagnosis: str | None = None
    treatment: str | None = None
    recommendations: str | None = None
    next_visit_at: date | None = None


class AppointmentRead(BaseModel):
    id: int
    pet_id: int
    appointment_date: datetime
    reason: str | None
    reason_category: ReasonCategory | None
    anamnesis: str | None
    diagnosis: str | None
    treatment: str | None
    recommendations: str | None
    next_visit_at: date | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AppointmentUpdate(BaseModel):
    appointment_date: Annotated[
        AwareDatetime | None,
        BeforeValidator(reject_none),
    ] = None
    reason: str | None = Field(default=None, max_length=256)
    reason_category: ReasonCategory | None = None
    anamnesis: str | None = None
    diagnosis: str | None = None
    treatment: str | None = None
    recommendations: str | None = None
    next_visit_at: date | None = None
