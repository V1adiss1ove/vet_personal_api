from datetime import date, datetime
from enum import Enum
from typing import TYPE_CHECKING

from sqlalchemy import TIMESTAMP, ForeignKey, String, Text, func
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.pet import Pet


class ReasonCategory(str, Enum):
    CHECKUP = "checkup"  # плановый осмотр
    VACCINATION = "vaccination"  # вакцинация
    ILLNESS = "illness"  # заболевание
    EMERGENCY = "emergency"  # экстренно
    SURGERY = "surgery"  # операция
    FOLLOW_UP = "follow_up"  # контрольный приём
    OTHER = "other"


class Appointment(Base):
    appointment_date: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True))
    reason: Mapped[str | None] = mapped_column(String(length=256))
    reason_category: Mapped[ReasonCategory | None] = mapped_column(
        SQLEnum(ReasonCategory, name="reason_category", native_enum=False)
    )
    anamnesis: Mapped[str | None] = mapped_column(Text)
    diagnosis: Mapped[str | None] = mapped_column(Text)
    treatment: Mapped[str | None] = mapped_column(Text)
    recommendations: Mapped[str | None] = mapped_column(Text)
    next_visit_at: Mapped[date | None]
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )
    pet_id: Mapped[int] = mapped_column(
        ForeignKey("pets.id", ondelete="CASCADE"),
    )
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    pet: Mapped["Pet"] = relationship(back_populates="appointments")
