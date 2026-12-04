REGISTER_URL = "/api/v1/auth/register"
LOGIN_URL = "/api/v1/auth/login"

EMAIL_ALICE = "alice@mail.ru"
EMAIL_BOB = "bob@gmail.com"
PASSWORD = "secret123"


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def make_client_data(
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


async def register(client, email=EMAIL_ALICE, password=PASSWORD):
    return await client.post(
        url=REGISTER_URL,
        json={"email": email, "password": password},
    )


async def login(client, email=EMAIL_ALICE, password=PASSWORD):
    return await client.post(
        url=LOGIN_URL,
        json={"email": email, "password": password},
    )


async def register_and_login(client, email=EMAIL_ALICE):
    await register(client, email)
    response = await login(client, email)

    return response.json()["access_token"]


async def create_client(client, token: str, data: dict):
    return await client.post(
        url="/api/v1/clients/",
        json=data,
        headers=auth(token),
    )


async def create_client_and_get_id(client, token, data):
    response = await create_client(client, token=token, data=data)
    return response.json()["id"]
