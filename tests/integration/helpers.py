from httpx import AsyncClient, Response

REGISTER_URL = "/api/v1/auth/register"
LOGIN_URL = "/api/v1/auth/login"

EMAIL_ALICE = "alice@mail.ru"
EMAIL_BOB = "bob@gmail.com"
PASSWORD = "secret123"


def auth(token: str) -> str:
    return {"Authorization": f"Bearer {token}"}


def make_client_data(
    email: str | None = None,
    full_name: str = "Leonardo DiCaprio",
    phone: str = "89887775511",
    address: str | None = None,
) -> dict[str, str | None]:
    return {
        "email": email,
        "full_name": full_name,
        "phone": phone,
        "address": address,
    }


async def register(
    client: AsyncClient,
    email: str = EMAIL_ALICE,
    password: str = PASSWORD,
) -> Response:
    return await client.post(
        url=REGISTER_URL,
        json={"email": email, "password": password},
    )


async def login(
    client: AsyncClient,
    email: str = EMAIL_ALICE,
    password: str = PASSWORD,
) -> Response:
    return await client.post(
        url=LOGIN_URL,
        json={"email": email, "password": password},
    )


async def register_and_login(
    client: AsyncClient,
    email: str = EMAIL_ALICE,
) -> str:
    r = await register(client, email)
    assert r.status_code == 201, (
        f"register failed for {email}: {r.status_code} {r.text}"
    )

    r = await login(client, email)
    assert r.status_code == 200, f"login failed for {email}: {r.status_code} {r.text}"

    return r.json()["access_token"]


async def create_client(
    client: AsyncClient,
    token: str,
    data: dict[str, str | None],
) -> Response:
    return await client.post(
        url="/api/v1/clients/",
        json=data,
        headers=auth(token),
    )


async def create_client_and_get_id(
    client: AsyncClient,
    token: str,
    data: dict[str, str | None],
) -> int:
    response = await create_client(client, token=token, data=data)
    assert response.status_code == 201, response.text
    return response.json()["id"]
