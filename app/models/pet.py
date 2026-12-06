from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from typing import TYPE_CHECKING

from sqlalchemy import TIMESTAMP, ForeignKey, Numeric, String, func
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.appointment import Appointment
    from app.models.client import Client


class PetGender(str, Enum):
    male = "male"
    female = "female"
    unknown = "unknown"


class PetSpecies(str, Enum):
    cat = "cat"
    dog = "dog"
    rabbit = "rabbit"
    bird = "bird"
    rodent = "rodent"
    other = "other"


class Pet(Base):
    name: Mapped[str] = mapped_column(String(128))
    species: Mapped[PetSpecies] = mapped_column(
        SQLEnum(PetSpecies, name="pet_species", native_enum=False)
    )
    breed: Mapped[str | None] = mapped_column(String(256))
    gender: Mapped[PetGender] = mapped_column(
        SQLEnum(PetGender, name="pet_gender", native_enum=False)
    )
    birth_date: Mapped[date | None]
    weight: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    notes: Mapped[str | None] = mapped_column(String(2000))
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )

    client_id: Mapped[int] = mapped_column(
        ForeignKey("clients.id", ondelete="CASCADE"),
    )
    client: Mapped["Client"] = relationship(back_populates="pets")
    appointments: Mapped[list["Appointment"]] = relationship(
        back_populates="pet", cascade="all, delete-orphan"
    )
