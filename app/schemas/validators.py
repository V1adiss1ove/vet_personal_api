from datetime import date


def check_password_too_long(value: str):
    if len(value.encode("utf-8")) > 72:
        raise ValueError("The password is too long")
    return value


def check_date(value: date) -> date:
    if value is not None and value > date.today():
        raise ValueError("Invalid data")
    return value


def reject_none(value):
    if value is None:
        raise ValueError("Value cannot be null")
    return value
