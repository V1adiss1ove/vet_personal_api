import pytest

from tests.integration.helpers import LOGIN_URL, _register, make_login_payload


@pytest.fixture
async def registered_user(client):
    response = await _register(client)
    assert response.status_code == 201

    return response.json()


@pytest.fixture
async def auth_headers(client, registered_user):
    response = await client.post(url=LOGIN_URL, json=make_login_payload())
    assert response.status_code == 200

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}
