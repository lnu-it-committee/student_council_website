from typing import Any
from urllib.parse import urlparse

from pydantic_core import PydanticCustomError

PG_INT32_MAX = 2_147_483_647
ALLOWED_HTTP_SCHEMES = frozenset({"http", "https"})


def blank_to_none(value: Any) -> Any:
    if isinstance(value, str):
        return value.strip() or None
    return value


def reject_null_bytes(value: Any) -> Any:
    if isinstance(value, str) and "\x00" in value:
        raise PydanticCustomError("null_byte", "Рядок не може містити нульові байти")
    return value


def validate_http_url(value: Any) -> Any:
    if not isinstance(value, str):
        return value
    cleaned = value.strip()
    if not cleaned:
        return cleaned
    if "\x00" in cleaned:
        raise PydanticCustomError("null_byte", "URL не може містити нульові байти")
    parsed = urlparse(cleaned)
    if parsed.scheme.lower() not in ALLOWED_HTTP_SCHEMES or not parsed.netloc:
        raise PydanticCustomError(
            "invalid_http_url",
            "URL має починатися з http:// або https://",
        )
    return cleaned


def validate_optional_http_url(value: Any) -> Any:
    cleaned = blank_to_none(value)
    if cleaned is None:
        return None
    return validate_http_url(cleaned)
