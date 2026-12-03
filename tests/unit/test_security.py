from app.core.security import (
    decode_token,
    encode_token,
    hash_password,
    verify_password,
)

PASSWORD = "secret123"
USER_ID = 11


def test_verify_password_ok():
    hashed_pw = hash_password(password=PASSWORD).decode()

    assert verify_password(PASSWORD, hashed_pw) is True


def test_verify_password_wrong():
    hashed_pw = hash_password(password=PASSWORD).decode()
    assert verify_password("wrong-password", hashed_pw) is False


def test_encode_and_decode_token():
    token = encode_token(subject=USER_ID)
    assert isinstance(token, str)
    assert token

    payload = decode_token(token=token)
    assert payload is not None
    assert payload["sub"] == str(USER_ID)


def test_decode_invalid_token():
    payload = decode_token(token="not-a-real-token")
    assert payload is None
