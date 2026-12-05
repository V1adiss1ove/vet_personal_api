from datetime import date
from decimal import Decimal

from app.models.pet import PetGender, PetSpecies
from tests.integration.helpers import auth, make_client_data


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


async def test_create_pet(client, alice_token, alice_client_id):
    pet_data = make_pets_data()
    response = await create_pet(
        client,
        token=alice_token,
        client_id=alice_client_id,
        data=pet_data,
    )
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == pet_data["name"]
    assert body["species"] == pet_data["species"]
    assert body["gender"] == pet_data["gender"]
    assert "id" in body


async def test_get_pet_by_id(client, alice_token, alice_client_id):
    pet_data = make_pets_data()
    pet_id = await create_pet_and_get_id(
        client,
        token=alice_token,
        client_id=alice_client_id,
        data=pet_data,
    )
    response = await client.get(
        url=f"/api/v1/clients/{alice_client_id}/pets/{pet_id}",
        headers=auth(alice_token),
    )

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == pet_id
    assert body["name"] == pet_data["name"]
    assert body["species"] == pet_data["species"]
    assert body["gender"] == pet_data["gender"]


async def test_get_pets_list(client, alice_token, alice_client_id):
    pet_data_1 = make_pets_data()
    pet_data_2 = make_pets_data(name="Loki", species=PetSpecies.cat)

    await create_pet(client, alice_token, alice_client_id, pet_data_1)
    await create_pet(client, alice_token, alice_client_id, pet_data_2)

    response = await client.get(
        url=f"/api/v1/clients/{alice_client_id}/pets/",
        headers=auth(alice_token),
    )

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 2


async def test_update_pet(client, alice_token, alice_client_id):
    pet_data = make_pets_data()
    update_data = {
        "name": "Kitty",
        "species": PetSpecies.cat,
        "gender": PetGender.female,
    }
    pet_id = await create_pet_and_get_id(
        client,
        token=alice_token,
        client_id=alice_client_id,
        data=pet_data,
    )
    response = await client.patch(
        url=f"/api/v1/clients/{alice_client_id}/pets/{pet_id}",
        json=update_data,
        headers=auth(alice_token),
    )
    assert response.status_code == 200
    body = response.json()
    assert body["name"] == update_data["name"]
    assert body["species"] == update_data["species"]
    assert body["gender"] == update_data["gender"]


async def test_delete_pet(client, alice_token, alice_client_id):
    pet_data = make_pets_data()
    pet_id = await create_pet_and_get_id(
        client,
        token=alice_token,
        client_id=alice_client_id,
        data=pet_data,
    )
    response = await client.delete(
        url=f"/api/v1/clients/{alice_client_id}/pets/{pet_id}",
        headers=auth(alice_token),
    )
    assert response.status_code == 204


async def test_delete_pet_not_found(client, alice_token, alice_client_id):
    response = await client.delete(
        url=f"/api/v1/clients/{alice_client_id}/pets/99999",
        headers=auth(alice_token),
    )
    assert response.status_code == 404
    body = response.json()
    assert body["detail"] == "Pet not found"


async def test_pets_require_auth(client, alice_client_id):
    response = await client.get(url=f"/api/v1/clients/{alice_client_id}/pets/")
    assert response.status_code == 401


async def test_create_pet_in_other_user_client(
    client,
    alice_token,
    bob_client_id,
):
    """Alice cannot create a pet in Bob's client"""
    pet_data = make_pets_data()
    response = await create_pet(
        client,
        token=alice_token,
        client_id=bob_client_id,
        data=pet_data,
    )
    assert response.status_code == 404


async def test_get_pet_from_other_user_client(
    client,
    alice_token,
    bob_token,
    alice_client_id,
):
    pet_data = make_pets_data()
    pet_id = await create_pet_and_get_id(
        client,
        token=alice_token,
        client_id=alice_client_id,
        data=pet_data,
    )

    response = await client.get(
        url=f"/api/v1/clients/{alice_client_id}/pets/{pet_id}",
        headers=auth(bob_token),
    )
    assert response.status_code == 404


async def test_get_pet_other_client_same_user(
    client,
    alice_token,
    alice_client_id,
):
    pet_data = make_pets_data()
    second_client = await client.post(
        url="/api/v1/clients/",
        json=make_client_data(full_name="Second client"),
        headers=auth(alice_token),
    )
    assert second_client.status_code == 201
    second_client_id = second_client.json()["id"]

    pet_id = await create_pet_and_get_id(
        client,
        token=alice_token,
        client_id=alice_client_id,
        data=pet_data,
    )
    response = await client.get(
        url=f"/api/v1/clients/{second_client_id}/pets/{pet_id}",
        headers=auth(alice_token),
    )
    assert response.status_code == 404


async def test_update_pet_from_other_user_client(
    client,
    alice_token,
    bob_token,
    alice_client_id,
):
    pet_data = make_pets_data()
    update_data = {
        "name": "Kitty",
        "species": PetSpecies.cat,
        "gender": PetGender.female,
    }
    pet_id = await create_pet_and_get_id(
        client,
        token=alice_token,
        client_id=alice_client_id,
        data=pet_data,
    )

    response = await client.patch(
        url=f"/api/v1/clients/{alice_client_id}/pets/{pet_id}",
        json=update_data,
        headers=auth(bob_token),
    )
    assert response.status_code == 404
