import logging

import httpx
import pytest

from config import DEFAULT_JWT_SECRET_KEY, Settings
from core.logging_setup import setup_logging
from core.security import create_access_token
from tests.helpers import ADMIN_EMAIL


def test_settings_production_validation() -> None:
    with pytest.raises(ValueError, match="JWT_SECRET_KEY"):
        Settings(ENVIRONMENT="production", JWT_SECRET_KEY=DEFAULT_JWT_SECRET_KEY)

    with pytest.raises(ValueError, match="JWT_SECRET_KEY"):
        Settings(ENVIRONMENT="production", JWT_SECRET_KEY="too-short")

    with pytest.raises(ValueError, match="CORS_ORIGINS"):
        Settings(
            ENVIRONMENT="production",
            JWT_SECRET_KEY="x" * 32,
            CORS_ORIGINS="*",
        )

    prod = Settings(
        ENVIRONMENT="production",
        JWT_SECRET_KEY="x" * 32,
        CORS_ORIGINS="https://studrada.example.com/",
        TELEGRAM_BOT_TOKEN="   ",
        TELEGRAM_ADMIN_CHAT_ID="",
    )
    assert prod.CORS_ORIGINS == ["https://studrada.example.com"]
    assert prod.TELEGRAM_BOT_TOKEN is None
    assert prod.TELEGRAM_ADMIN_CHAT_ID is None


def test_settings_rejects_invalid_algorithm_expire_and_json_cors() -> None:
    with pytest.raises(ValueError):
        Settings(JWT_ALGORITHM="none")

    with pytest.raises(ValueError):
        Settings(ACCESS_TOKEN_EXPIRE_MINUTES=0)

    with pytest.raises(ValueError):
        Settings(CORS_ORIGINS="[invalid-json")


async def test_validation_error_masks_password_in_missing_body_input(
    client: httpx.AsyncClient,
) -> None:
    response = await client.post("/auth/login", json={"password": "my-secret-password"})
    assert response.status_code == 422
    detail = response.json()["detail"]
    assert detail[0]["input"]["password"] == "***"
    assert "my-secret-password" not in response.text


async def test_login_rate_limit(client: httpx.AsyncClient, admin: int) -> None:
    for _ in range(10):
        resp = await client.post(
            "/auth/login",
            json={"email": ADMIN_EMAIL, "password": "wrong-password"},
        )
        assert resp.status_code == 401

    limited = await client.post(
        "/auth/login",
        json={"email": ADMIN_EMAIL, "password": "wrong-password"},
    )
    assert limited.status_code == 429
    assert "retry-after" in limited.headers


async def test_jwt_sub_non_ascii_and_overflow_rejected(client: httpx.AsyncClient) -> None:
    for bad_sub in ("١٢", "0", "2147483648"):
        token = create_access_token(bad_sub)
        resp = await client.get("/admins", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 401


async def test_news_url_null_bytes_and_bounds(
    client: httpx.AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    bad_image = await client.post(
        "/news",
        json={
            "title": "Новина",
            "content": "Текст",
            "image_url": "javascript:alert(1)",
        },
        headers=auth_headers,
    )
    assert bad_image.status_code == 422

    null_byte = await client.post(
        "/news",
        json={"title": "Новина\x00", "content": "Текст"},
        headers=auth_headers,
    )
    assert null_byte.status_code == 422

    long_content = await client.post(
        "/news",
        json={"title": "Новина", "content": "x" * 50001},
        headers=auth_headers,
    )
    assert long_content.status_code == 422

    bad_id = await client.get("/news/2147483648")
    assert bad_id.status_code == 422


async def test_health_returns_503_when_db_fails(
    client: httpx.AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import main as app_main

    class FailingEngine:
        def connect(self) -> object:
            raise RuntimeError("db unavailable")

    monkeypatch.setattr(app_main, "engine", FailingEngine())
    response = await client.get("/health")
    assert response.status_code == 503
    assert response.json() == {"status": "degraded", "database": "disconnected"}


def test_setup_logging_quiets_http_clients() -> None:
    setup_logging()
    assert logging.getLogger("httpx").level == logging.WARNING
    assert logging.getLogger("httpcore").level == logging.WARNING
