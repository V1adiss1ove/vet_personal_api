from datetime import date
from decimal import Decimal

from app.models.pet import PetGender, PetSpecies
from tests.integration.helpers import auth


def make_pets_data(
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


async def create_pet(client, token, client_id, data):
    return await client.post(
        url=f"/clients/{client_id}/pets/",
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
    return response.json()["id"]
