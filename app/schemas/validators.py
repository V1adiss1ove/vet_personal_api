def check_password_too_long(value: str):
    if len(value.encode("utf-8")) > 72:
        raise ValueError("The password is too long")
    return value
