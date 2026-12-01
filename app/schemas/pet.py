from datetime import date, datetime
from decimal import Decimal
from typing import Annotated

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)

from app.models.pet import PetGender, PetSpecies


def check_date(value: date) -> date:
    if value is not None and value > date.today():
        raise ValueError("Invalid data")
    return value


class PetCreate(BaseModel):
    name: str = Field(min_length=2, max_length=128)
    species: PetSpecies
    breed: str | None = Field(default=None, min_length=3, max_length=256)
    gender: PetGender
    birth_date: Annotated[
        date | None,
        AfterValidator(check_date),
    ] = Field(default=None, examples=["2026-11-24"])
    weight: Decimal | None = Field(default=None, gt=0, max_digits=5, decimal_places=2)
    notes: str | None = Field(default=None, min_length=2, max_length=2000)


class PetRead(BaseModel):
    id: int
    name: str
    species: PetSpecies
    breed: str | None
    gender: PetGender
    birth_date: date | None
    weight: Decimal | None
    notes: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PetUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=128)
    species: PetSpecies | None = None
    breed: str | None = Field(default=None, min_length=3, max_length=256)
    gender: PetGender | None = None
    birth_date: Annotated[date | None, AfterValidator(check_date)] = None
    weight: Decimal | None = Field(default=None, gt=0, max_digits=5, decimal_places=2)
    notes: str | None = Field(default=None, min_length=2, max_length=2000)

    @model_validator(mode="after")
    def check_required_fields_for_pet(self):
        required = {"name", "species", "gender"}
        # model_fields_set - содержит явно переданные поля
        for field in required & self.model_fields_set:  # пересечение множеств
            if getattr(self, field) is None:
                raise ValueError(f"Field '{field}' cannot be null")
        return self
