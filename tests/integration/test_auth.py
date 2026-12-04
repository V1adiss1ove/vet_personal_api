import pytest

from app.schemas.token import TokenResponse
from tests.integration.helpers import (
    EMAIL,
    LOGIN_URL,
    REGISTER_URL,
    _register,
    make_login_payload,
)

# ===== REGISTER TESTS =====


async def test_register_ok(client):
    response = await _register(client)
    assert response.status_code == 201

    body = response.json()
    assert body["id"]
    assert body["email"] == EMAIL
    assert body["is_active"] is True
    assert "hashed_password" not in body
    assert "password" not in body


async def test_register_duplicate_email(client, registered_user):
    second_response = await _register(client)
    assert second_response.status_code == 409

    body = second_response.json()
    assert "already exists" in body["detail"]


@pytest.mark.parametrize(
    "password",
    ["", "a", "secret", "a" * 7],
    ids=["empty", "one-char", "six-chars", "seven-chars"],
)
async def test_register_short_password(client, password):
    response = await client.post(
        url=REGISTER_URL,
        json={"email": EMAIL, "password": password},
    )
    assert response.status_code == 422


async def test_register_too_long_password(client):
    response = await client.post(
        url=REGISTER_URL,
        json={"email": EMAIL, "password": "a" * 100},
    )

    assert response.status_code == 422


# ===== LOGIN TESTS =====


async def test_login_ok(client, registered_user):
    response = await client.post(url=LOGIN_URL, json=make_login_payload())
    assert response.status_code == 200

    token = TokenResponse.model_validate(response.json())
    assert token.token_type == "bearer"
    assert token.access_token


async def test_login_wrong_password(client, registered_user):
    response = await client.post(
        url=LOGIN_URL,
        json=make_login_payload(password="wrong-password"),
    )
    assert response.status_code == 401


async def test_login_unknown_user(client):
    response = await client.post(url=LOGIN_URL, json=make_login_payload())
    assert response.status_code == 401


async def test_login_too_long_password(client, registered_user):
    response = await client.post(
        url=LOGIN_URL,
        json={"email": EMAIL, "password": "a" * 100},
    )

    assert response.status_code == 422


# ===== USER/ME TESTS =====


async def test_me_with_token(client, auth_headers):
    response = await client.get(
        url="/api/v1/users/me",
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["email"] == EMAIL


async def test_me_requires_token(client):
    response = await client.get(url="/api/v1/users/me")
    assert response.status_code == 401


async def test_me_invalid_token(client):
    response = await client.get(
        url="/api/v1/users/me",
        headers={"Authorization": "Bearer not-a-real-token"},
    )
    assert response.status_code == 401
