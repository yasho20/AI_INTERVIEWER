import re
from typing import Iterable


def validate_email(email: str) -> bool:
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email.strip()))


def validate_required_fields(fields: Iterable[tuple[str, str]]) -> str | None:
    for label, value in fields:
        if not value or not value.strip():
            return f"{label} is required."
    return None


def clamp_score(value: object) -> int:
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise ValueError("Score must be an integer.")
    if number < 0 or number > 5:
        raise ValueError("Score must be between 0 and 5.")
    return number
