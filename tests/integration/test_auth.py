import pytest

from tests.integration.helpers import (
    EMAIL_ALICE,
    auth,
    login,
    register,
    register_and_login,
)

# ===== REGISTER TESTS =====


async def test_register_ok(client):
    response = await register(client)
    assert response.status_code == 201

    body = response.json()
    assert body["id"]
    assert body["email"] == EMAIL_ALICE
    assert body["is_active"] is True
    assert "hashed_password" not in body
    assert "password" not in body


async def test_register_duplicate_email(client):
    await register(client)
    response = await register(client)
    assert response.status_code == 409

    body = response.json()
    assert "already exists" in body["detail"]


@pytest.mark.parametrize(
    "password",
    ["", "a", "secret", "a" * 7],
    ids=["empty", "one-char", "six-chars", "seven-chars"],
)
async def test_register_short_password(client, password):
    response = await register(client, password=password)
    assert response.status_code == 422


async def test_register_too_long_password(client):
    response = await register(client, password="a" * 100)

    assert response.status_code == 422


# ===== LOGIN/LOGOUT TESTS =====


async def test_login_ok(client):
    await register(client)
    response = await login(client)
    assert response.status_code == 200

    body = response.json()
    assert body["access_token"]
    assert body["token_type"] == "bearer"

    assert "refresh_token" in response.cookies


async def test_login_wrong_password(client):
    await register(client)
    response = await login(client, password="wrong-password")

    assert response.status_code == 401


async def test_login_unknown_user(client):
    response = await login(client)
    assert response.status_code == 401


async def test_login_too_long_password(client):
    await register(client)
    response = await login(client, password="a" * 100)

    assert response.status_code == 422


async def test_logout_ok(client, alice_token):
    response = await client.post(url="/api/v1/auth/logout")
    assert response.status_code == 204
    assert "refresh_token" not in client.cookies


async def test_logout_all(client, alice_token):
    response = await client.post(
        url="/api/v1/auth/logout-all", headers=auth(alice_token)
    )
    assert response.status_code == 204
    assert "refresh_token" not in client.cookies


# ===== USER/ME TESTS =====


async def test_me_with_token(client):
    token = await register_and_login(client)
    response = await client.get(
        url="/api/v1/users/me",
        headers=auth(token),
    )
    assert response.status_code == 200
    assert response.json()["email"] == EMAIL_ALICE


async def test_me_requires_token(client):
    response = await client.get(url="/api/v1/users/me")
    assert response.status_code == 401


async def test_me_invalid_token(client):
    response = await client.get(
        url="/api/v1/users/me",
        headers={"Authorization": "Bearer not-a-real-token"},
    )
    assert response.status_code == 401


# ===== REFRESH TESTS =====


async def test_refresh_ok(client, alice_token):
    old_refresh_token = client.cookies["refresh_token"]
    response = await client.post(url="/api/v1/auth/refresh")
    assert response.status_code == 200
    assert "refresh_token" in response.cookies

    new_refresh_token = response.cookies["refresh_token"]
    body = response.json()
    assert body["access_token"]
    assert body["token_type"] == "bearer"
    assert new_refresh_token != old_refresh_token


async def test_refresh_without_cookie(client):
    response = await client.post(url="/api/v1/auth/refresh")
    assert response.status_code == 401
    body = response.json()
    assert body["detail"] == "Refresh token missing"


async def test_refresh_after_logout(client, alice_token):
    response = await client.post(url="/api/v1/auth/logout")
    assert response.status_code == 204

    response = await client.post(url="/api/v1/auth/refresh")
    assert response.status_code == 401


async def test_refresh_token_reuse(client, alice_token):
    # R1
    old_refresh_token = client.cookies["refresh_token"]

    # Rotation: R1 -> R2
    await client.post(url="/api/v1/auth/refresh")

    # Reuse R1
    response = await client.post(
        url="/api/v1/auth/refresh",
        headers={"Cookie": f"refresh_token={old_refresh_token}"},
    )
    assert response.status_code == 401

    body = response.json()
    assert body["detail"] == "Token reuse detected"
    assert "refresh_token" not in client.cookies


async def test_refresh_token_family_revoked_after_reuse(client, alice_token):
    old_refresh_token = client.cookies["refresh_token"]
    # R1 -> R2
    await client.post("/api/v1/auth/refresh")
    new_refresh_token = client.cookies["refresh_token"]

    # Reuse R1 — revoke the entire family
    client.cookies.set("refresh_token", old_refresh_token)
    await client.post(
        "/api/v1/auth/refresh",
        headers={"Cookie": f"refresh_token={old_refresh_token}"},
    )
    # Verify that R2 is also revoked
    response = await client.post(
        "/api/v1/auth/refresh",
        headers={"Cookie": f"refresh_token={new_refresh_token}"},
    )

    assert response.status_code == 401
