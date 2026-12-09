from typing import Annotated

from fastapi import APIRouter, Query, status

from app.api.deps import CurrentUser, SessionDep
from app.schemas.appointment import (
    AppointmentCreate,
    AppointmentRead,
    AppointmentUpdate,
)
from app.services import appointment as appointment_service

router = APIRouter(prefix="/pets/{pet_id}/appointments", tags=["Appointments"])


@router.post("/", response_model=AppointmentRead, status_code=status.HTTP_201_CREATED)
async def create_appointment(
    session: SessionDep,
    appoint_data: AppointmentCreate,
    pet_id: int,
    current_user: CurrentUser,
):
    return await appointment_service.create_appointment(
        session=session,
        appoint_data=appoint_data,
        pet_id=pet_id,
        user_id=current_user.id,
    )


@router.get("/", response_model=list[AppointmentRead])
async def list_appointments(
    session: SessionDep,
    pet_id: int,
    current_user: CurrentUser,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(gt=0, le=100)] = 20,
):
    return await appointment_service.list_pet_appointments(
        session=session,
        pet_id=pet_id,
        user_id=current_user.id,
        skip=skip,
        limit=limit,
    )


@router.get("/{appoint_id}", response_model=AppointmentRead)
async def get_appointment(
    session: SessionDep,
    pet_id: int,
    appoint_id: int,
    current_user: CurrentUser,
):
    return await appointment_service.get_pet_appointment(
        session=session,
        pet_id=pet_id,
        appoint_id=appoint_id,
        user_id=current_user.id,
    )


@router.patch("/{appoint_id}", response_model=AppointmentRead)
async def update_appointment(
    session: SessionDep,
    appoint_data: AppointmentUpdate,
    pet_id: int,
    appoint_id: int,
    current_user: CurrentUser,
):
    return await appointment_service.update_pet_appointment(
        session=session,
        appoint_data=appoint_data,
        pet_id=pet_id,
        appoint_id=appoint_id,
        user_id=current_user.id,
    )


@router.delete("/{appoint_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_appointment(
    session: SessionDep,
    pet_id: int,
    appoint_id: int,
    current_user: CurrentUser,
):
    await appointment_service.delete_pet_appointment(
        session=session,
        pet_id=pet_id,
        appoint_id=appoint_id,
        user_id=current_user.id,
    )
