from datetime import date
from decimal import Decimal

from httpx import AsyncClient, Response

from app.models.pet import PetGender, PetSpecies

REGISTER_URL = "/api/v1/auth/register"
LOGIN_URL = "/api/v1/auth/login"

EMAIL_ALICE = "alice@mail.ru"
EMAIL_BOB = "bob@gmail.com"
PASSWORD = "secret123"


def auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def make_client_data(
    email: str | None = None,
    full_name: str = "Leonardo DiCaprio",
    phone: str = "89887775511",
    address: str | None = None,
) -> dict[str, str | None]:
    return {
        "email": email,
        "full_name": full_name,
        "phone": phone,
        "address": address,
    }


def make_pet_data(
    name: str = "Rex",
    species: PetSpecies = PetSpecies.dog,
    breed: str | None = None,
    gender: PetGender = PetGender.male,
    birth_date: date | None = None,
    weight: Decimal | None = None,
    notes: str | None = None,
) -> dict:
    return {
        "name": name,
        "species": species,
        "breed": breed,
        "gender": gender,
        "birth_date": birth_date,
        "weight": weight,
        "notes": notes,
    }


async def register(
    client: AsyncClient,
    email: str = EMAIL_ALICE,
    password: str = PASSWORD,
) -> Response:
    return await client.post(
        url=REGISTER_URL,
        json={"email": email, "password": password},
    )


async def login(
    client: AsyncClient,
    email: str = EMAIL_ALICE,
    password: str = PASSWORD,
) -> Response:
    return await client.post(
        url=LOGIN_URL,
        json={"email": email, "password": password},
    )


async def register_and_login(
    client: AsyncClient,
    email: str = EMAIL_ALICE,
) -> str:
    r = await register(client, email)
    assert r.status_code == 201, (
        f"register failed for {email}: {r.status_code} {r.text}"
    )

    r = await login(client, email)
    assert r.status_code == 200, f"login failed for {email}: {r.status_code} {r.text}"

    return r.json()["access_token"]


async def create_client(
    client: AsyncClient,
    token: str,
    data: dict[str, str | None],
) -> Response:
    return await client.post(
        url="/api/v1/clients/",
        json=data,
        headers=auth(token),
    )


async def create_client_and_get_id(
    client: AsyncClient,
    token: str,
    data: dict[str, str | None],
) -> int:
    response = await create_client(client, token=token, data=data)
    assert response.status_code == 201, response.text
    return response.json()["id"]


async def create_pet(client, token, client_id, data):
    return await client.post(
        url=f"/api/v1/clients/{client_id}/pets/",
        json=data,
        headers=auth(token),
    )


async def create_pet_and_get_id(client, token, client_id, data):
    response = await create_pet(
        client,
        token=token,
        client_id=client_id,
        data=data,
    )
    assert response.status_code == 201, response.text
    return response.json()["id"]
