from tests.integration.helpers import EMAIL_ALICE, auth


async def _create_client(
    client,
    token,
    full_name="Leonardo DiCaprio",
    phone="89887775511",
):
    return await client.post(
        url="/api/v1/clients/",
        json={"full_name": full_name, "phone": phone},
        headers=auth(token),
    )


async def _get_client_id(client, token):
    response = await _create_client(client, token=token)
    return response.json()["id"]


async def test_create_client(client, alice_token):
    response = await _create_client(client, token=alice_token)
    assert response.status_code == 201

    body = response.json()
    assert "id" in body
    assert "user_id" not in body


async def test_read_client(client, alice_token):
    client_id = await _get_client_id(client, token=alice_token)

    response = await client.get(
        url=f"/api/v1/clients/{client_id}", headers=auth(alice_token)
    )
    assert response.status_code == 200

    body = response.json()
    assert body["id"] == client_id
    assert body["full_name"] == "Leonardo DiCaprio"
    assert body["phone"] == "89887775511"


async def test_read_clients(client, alice_token):
    await _create_client(client, token=alice_token)
    await _create_client(
        client, token=alice_token, full_name="Johnny Depp", phone="89628889911"
    )

    response = await client.get(
        url="/api/v1/clients/",
        headers=auth(alice_token),
    )
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 2


async def test_update_client(client, alice_token):
    client_id = await _get_client_id(client, token=alice_token)

    response = await client.patch(
        url=f"/api/v1/clients/{client_id}",
        json={"email": EMAIL_ALICE},
        headers=auth(alice_token),
    )

    assert response.status_code == 200
    assert response.json()["email"] == EMAIL_ALICE


async def test_delete_client(client, alice_token):
    client_id = await _get_client_id(client, token=alice_token)

    response = await client.delete(
        url=f"/api/v1/clients/{client_id}",
        headers=auth(alice_token),
    )
    assert response.status_code == 204

    response = await client.delete(
        url=f"/api/v1/clients/{client_id}",
        headers=auth(alice_token),
    )
    assert response.status_code == 404
    body = response.json()
    assert body["detail"] == "Client not found"
