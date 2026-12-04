from tests.integration.helpers import auth


def _make_client_data(
    email=None,
    full_name="Leonardo DiCaprio",
    phone="89887775511",
    address=None,
):
    return {
        "email": email,
        "full_name": full_name,
        "phone": phone,
        "address": address,
    }


async def _create_client(client, token: str, data: dict):
    return await client.post(
        url="/api/v1/clients/",
        json=data,
        headers=auth(token),
    )


async def _create_client_and_get_id(client, token, data):
    response = await _create_client(client, token=token, data=data)
    return response.json()["id"]


async def test_create_client(client, alice_token):
    data = _make_client_data()
    response = await _create_client(client, token=alice_token, data=data)
    assert response.status_code == 201

    body = response.json()
    assert body["full_name"] == data["full_name"]
    assert body["phone"] == data["phone"]
    assert "id" in body
    assert "user_id" not in body


async def test_get_client_by_id(client, alice_token):
    data = _make_client_data()
    client_id = await _create_client_and_get_id(client, token=alice_token, data=data)

    response = await client.get(
        url=f"/api/v1/clients/{client_id}", headers=auth(alice_token)
    )
    assert response.status_code == 200

    body = response.json()
    assert body["id"] == client_id
    assert body["full_name"] == data["full_name"]
    assert body["phone"] == data["phone"]


async def test_get_clients_list(client, alice_token):
    data_1 = _make_client_data()
    data_2 = _make_client_data(full_name="Johnny Depp", phone="89628889911")

    await _create_client(client, token=alice_token, data=data_1)
    await _create_client(client, token=alice_token, data=data_2)

    response = await client.get(
        url="/api/v1/clients/",
        headers=auth(alice_token),
    )
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 2


async def test_update_client(client, alice_token):
    data = _make_client_data()
    data_update = {"email": "client@gmail.com", "address": "Moscow"}
    client_id = await _create_client_and_get_id(client, token=alice_token, data=data)

    response = await client.patch(
        url=f"/api/v1/clients/{client_id}",
        json=data_update,
        headers=auth(alice_token),
    )

    assert response.status_code == 200
    body = response.json()
    assert body["email"] == data_update["email"]
    assert body["address"] == data_update["address"]


async def test_delete_client(client, alice_token):
    data = _make_client_data()
    client_id = await _create_client_and_get_id(client, token=alice_token, data=data)

    response = await client.delete(
        url=f"/api/v1/clients/{client_id}",
        headers=auth(alice_token),
    )
    assert response.status_code == 204


async def test_delete_client_not_found(client, alice_token):
    data = _make_client_data()
    client_id = await _create_client_and_get_id(client, token=alice_token, data=data)

    await client.delete(
        url=f"/api/v1/clients/{client_id}",
        headers=auth(alice_token),
    )
    response = await client.delete(
        url=f"/api/v1/clients/{client_id}",
        headers=auth(alice_token),
    )
    assert response.status_code == 404
    body = response.json()
    assert body["detail"] == "Client not found"


async def test_list_only_own_clients(client, alice_token, bob_token):
    bob_client = _make_client_data(full_name="Alex L", phone="89284446699")
    alice_client = _make_client_data(full_name="Kitty I", phone="89881110304")

    await _create_client(client, token=alice_token, data=alice_client)
    await _create_client(client, token=bob_token, data=bob_client)

    response = await client.get(url="/api/v1/clients/", headers=auth(alice_token))

    body = response.json()
    assert len(body) == 1
    assert body[0]["full_name"] == alice_client["full_name"]
    assert body[0]["phone"] == alice_client["phone"]


async def test_get_other_user_client(client, alice_token, bob_token):
    alice_client = _make_client_data(full_name="Kitty I", phone="89881110304")
    client_id = await _create_client_and_get_id(
        client, token=alice_token, data=alice_client
    )

    response = await client.get(
        url=f"/api/v1/clients/{client_id}", headers=auth(bob_token)
    )
    assert response.status_code == 404


async def test_update_other_user_client(client, alice_token, bob_token):
    alice_client = _make_client_data()
    data_update = {"email": "client@gmail.com", "address": "Moscow"}
    client_id = await _create_client_and_get_id(
        client, token=alice_token, data=alice_client
    )

    response = await client.patch(
        url=f"/api/v1/clients/{client_id}",
        json=data_update,
        headers=auth(bob_token),
    )
    assert response.status_code == 404
