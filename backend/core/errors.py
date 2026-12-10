"""Обробники помилок FastAPI, спільні для всього застосунку."""

from fastapi import Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.status import HTTP_422_UNPROCESSABLE_CONTENT

SECRET_FIELD_MARKERS: tuple[str, ...] = ("password",)


def _is_secret_field(location: tuple[int | str, ...]) -> bool:
    """Чи стосується помилка поля з секретом (напр. ``password``)."""
    return any(
        isinstance(part, str) and any(marker in part.lower() for marker in SECRET_FIELD_MARKERS)
        for part in location
    )


async def validation_exception_handler(
    _request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    """Повертає ``422`` у стандартному форматі FastAPI, але без відкритих паролів.

    Стандартний обробник FastAPI кладе в кожну помилку поле ``input`` —
    значення, яке надіслав клієнт. Для поля ``password`` це означає, що
    відкритий пароль (напр. закороткий у ``POST /admins``) опиниться в тілі
    відповіді, а звідти — у логах проксі чи системи моніторингу. Тут
    ``input`` прибирається з помилок полів, у назві яких є ``password``;
    решта відповіді (``type``, ``loc``, ``msg``) не змінюється, тож фронтенд
    читає ``detail[0].msg`` як і раніше.
    """
    errors = [
        {key: value for key, value in error.items() if key != "input"}
        if _is_secret_field(tuple(error.get("loc", ())))
        else error
        for error in exc.errors()
    ]
    return JSONResponse(
        status_code=HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": jsonable_encoder(errors)},
    )
