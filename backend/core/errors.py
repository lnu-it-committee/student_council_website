from typing import Any

from fastapi import Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.status import HTTP_422_UNPROCESSABLE_CONTENT

SECRET_FIELD_MARKERS: tuple[str, ...] = ("password",)


def _is_secret_name(name: str) -> bool:
    lowered = name.lower()
    return any(marker in lowered for marker in SECRET_FIELD_MARKERS)


def _is_secret_field(location: tuple[int | str, ...]) -> bool:
    return any(isinstance(part, str) and _is_secret_name(part) for part in location)


def _sanitize_value(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            key: "***" if isinstance(key, str) and _is_secret_name(key) else _sanitize_value(val)
            for key, val in value.items()
        }
    if isinstance(value, list):
        return [_sanitize_value(item) for item in value]
    return value


def _sanitize_error(error: dict[str, Any]) -> dict[str, Any]:
    loc = tuple(error.get("loc", ()))
    if _is_secret_field(loc):
        return {key: value for key, value in error.items() if key != "input"}
    if "input" not in error:
        return error
    sanitized = dict(error)
    sanitized["input"] = _sanitize_value(error["input"])
    return sanitized


async def validation_exception_handler(
    _request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    errors = [_sanitize_error(error) for error in exc.errors()]
    return JSONResponse(
        status_code=HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": jsonable_encoder(errors)},
    )
