import pytest

from tests.integration.helpers import (
    EMAIL_ALICE,
    EMAIL_BOB,
    register_and_login,
)


@pytest.fixture
async def alice_token(client):
    return await register_and_login(client, email=EMAIL_ALICE)


@pytest.fixture
async def bob_token(client):
    return await register_and_login(client, email=EMAIL_BOB)
