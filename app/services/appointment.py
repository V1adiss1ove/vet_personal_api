from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.appointment import Appointment
from app.models.client import Client
from app.models.pet import Pet
from app.schemas.appointment import (
    AppointmentCreate,
    AppointmentUpdate,
)
from app.services.pet import get_pet


async def create_appointment(
    *,
    session: AsyncSession,
    appoint_data: AppointmentCreate,
    pet_id: int,
    user_id: int,
) -> Appointment:
    pet = await get_pet(
        session=session,
        pet_id=pet_id,
        user_id=user_id,
    )
    appointment = Appointment(
        **appoint_data.model_dump(),
        pet_id=pet.id,
        user_id=user_id,
    )

    session.add(appointment)
    await session.commit()
    await session.refresh(appointment)

    return appointment


async def get_pet_appointment(
    *,
    session: AsyncSession,
    appoint_id: int,
    pet_id: int,
    user_id: int,
) -> Appointment:
    result = await session.execute(
        select(Appointment)
        .join(Pet, Appointment.pet_id == Pet.id)
        .join(Client, Pet.client_id == Client.id)
        .where(
            Appointment.id == appoint_id,
            Pet.id == pet_id,
            Client.user_id == user_id,
        )
    )
    appointment = result.scalar_one_or_none()

    if appointment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Appointment not found",
        )

    return appointment


async def list_pet_appointments(
    *,
    session: AsyncSession,
    pet_id: int,
    user_id: int,
    skip: int = 0,
    limit: int = 20,
) -> list[Appointment]:
    pet = await get_pet(
        session=session,
        pet_id=pet_id,
        user_id=user_id,
    )
    result = await session.execute(
        select(Appointment)
        .where(Appointment.pet_id == pet.id)
        .order_by(Appointment.appointment_date.desc())
        .offset(skip)
        .limit(limit)
    )

    return result.scalars().all()


async def update_pet_appointment(
    *,
    session: AsyncSession,
    appoint_data: AppointmentUpdate,
    appoint_id: int,
    pet_id: int,
    user_id: int,
) -> Appointment:
    appointment = await get_pet_appointment(
        session=session,
        appoint_id=appoint_id,
        pet_id=pet_id,
        user_id=user_id,
    )
    data = appoint_data.model_dump(exclude_unset=True)
    if not data:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="At least one field must be provided",
        )

    for field, value in data.items():
        setattr(appointment, field, value)

    await session.commit()
    await session.refresh(appointment)

    return appointment


async def delete_pet_appointment(
    *,
    session: AsyncSession,
    appoint_id: int,
    pet_id: int,
    user_id: int,
) -> None:
    appointment = await get_pet_appointment(
        session=session,
        appoint_id=appoint_id,
        pet_id=pet_id,
        user_id=user_id,
    )
    await session.delete(appointment)
    await session.commit()
