from app.schemas.user import UserAuthenticate, UserCreate

REGISTER_URL = "/api/v1/auth/register"
LOGIN_URL = "/api/v1/auth/login"

EMAIL = "alice@mail.ru"
PASSWORD = "secret123"


def make_register_payload(email=EMAIL, password=PASSWORD):
    return UserCreate(email=email, password=password).model_dump()


def make_login_payload(email=EMAIL, password=PASSWORD):
    return UserAuthenticate(email=email, password=password).model_dump()


async def _register(client, email=EMAIL, password=PASSWORD):
    return await client.post(
        url=REGISTER_URL,
        json=make_register_payload(email, password),
    )
