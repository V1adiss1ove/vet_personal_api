import pytest

from tests.integration.helpers import (
    EMAIL_ALICE,
    EMAIL_BOB,
    create_client_and_get_id,
    make_client_data,
    register_and_login,
)


@pytest.fixture
async def alice_token(client):
    return await register_and_login(client, email=EMAIL_ALICE)


@pytest.fixture
async def bob_token(client):
    return await register_and_login(client, email=EMAIL_BOB)


@pytest.fixture
async def alice_client_id(client, alice_token):
    alice_client = make_client_data()
    return await create_client_and_get_id(client, token=alice_token, data=alice_client)


@pytest.fixture
async def bob_client_id(client, alice_token):
    bob_client = make_client_data()
    return await create_client_and_get_id(client, token=alice_token, data=bob_client)
