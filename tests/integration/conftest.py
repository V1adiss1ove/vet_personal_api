import pytest
from httpx import AsyncClient

from tests.integration.helpers import (
    EMAIL_ALICE,
    EMAIL_BOB,
    create_client_and_get_id,
    create_pet_and_get_id,
    make_client_data,
    make_pets_data,
    register_and_login,
)


@pytest.fixture
async def alice_token(client: AsyncClient) -> str:
    return await register_and_login(client, email=EMAIL_ALICE)


@pytest.fixture
async def bob_token(client: AsyncClient) -> str:
    return await register_and_login(client, email=EMAIL_BOB)


@pytest.fixture
async def alice_client_id(client: AsyncClient, alice_token: str) -> int:
    alice_client = make_client_data()
    return await create_client_and_get_id(client, token=alice_token, data=alice_client)


@pytest.fixture
async def bob_client_id(client: AsyncClient, bob_token: str) -> int:
    bob_client = make_client_data()
    return await create_client_and_get_id(client, token=bob_token, data=bob_client)


@pytest.fixture
async def alice_client_pet_id(
    client: AsyncClient,
    alice_token: str,
    alice_client_id,
) -> int:
    pet_data = make_pets_data()
    return await create_pet_and_get_id(
        client,
        token=alice_token,
        client_id=alice_client_id,
        data=pet_data,
    )


@pytest.fixture
async def bob_client_pet_id(
    client: AsyncClient,
    bob_token: str,
    bob_client_id: int,
) -> int:
    pet_data = make_pets_data()
    return await create_pet_and_get_id(
        client,
        token=bob_token,
        client_id=bob_client_id,
        data=pet_data,
    )
