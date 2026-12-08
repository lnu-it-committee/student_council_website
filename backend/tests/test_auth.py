"""Тести входу адміністратора ``POST /auth/login`` та перевірки JWT-токена.

Вхід в адмінку — найкритичніше місце: якщо він зламається, ніхто
не зможе публікувати новини, а якщо стане «надто поблажливим» — доступ
отримають сторонні. Тому перевіряємо обидва напрямки.
"""

import httpx
from conftest import ADMIN_EMAIL, ADMIN_PASSWORD


async def test_login_with_valid_credentials_returns_token(
    client: httpx.AsyncClient,
    admin: int,
) -> None:
    """Правильні email і пароль → ``200`` і JWT-токен типу ``bearer``."""
    response = await client.post(
        "/auth/login",
        json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert isinstance(body["access_token"], str) and body["access_token"]


async def test_login_email_is_case_insensitive(client: httpx.AsyncClient, admin: int) -> None:
    """Email із пробілами та в іншому регістрі все одно дає вхід."""
    response = await client.post(
        "/auth/login",
        json={"email": f"  {ADMIN_EMAIL.upper()} ", "password": ADMIN_PASSWORD},
    )

    assert response.status_code == 200


async def test_issued_token_grants_access_to_protected_endpoint(
    client: httpx.AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Виданий токен справді відкриває закритий ендпоінт (створення новини)."""
    response = await client.post(
        "/news",
        json={"title": "Перевірка токена", "content": "Текст"},
        headers=auth_headers,
    )

    assert response.status_code == 201


async def test_login_with_wrong_password_returns_401(
    client: httpx.AsyncClient,
    admin: int,
) -> None:
    """Невірний пароль → ``401``, токен не видається."""
    response = await client.post(
        "/auth/login",
        json={"email": ADMIN_EMAIL, "password": "wrong-password"},
    )

    assert response.status_code == 401
    assert "access_token" not in response.json()


async def test_login_with_unknown_email_returns_401(client: httpx.AsyncClient) -> None:
    """Неіснуючий email → ``401`` (та сама відповідь, що й на невірний пароль)."""
    response = await client.post(
        "/auth/login",
        json={"email": "nobody@example.com", "password": ADMIN_PASSWORD},
    )

    assert response.status_code == 401


async def test_login_of_inactive_admin_returns_401(client: httpx.AsyncClient, make_admin) -> None:
    """Деактивований адмін не може увійти навіть з правильним паролем."""
    await make_admin("inactive@example.com", "inactive-pass-1", is_active=False)

    response = await client.post(
        "/auth/login",
        json={"email": "inactive@example.com", "password": "inactive-pass-1"},
    )

    assert response.status_code == 401


async def test_invalid_token_is_rejected_with_401(client: httpx.AsyncClient) -> None:
    """Підроблений або пошкоджений токен не приймається закритими ендпоінтами."""
    response = await client.post(
        "/news",
        json={"title": "Заголовок", "content": "Текст"},
        headers={"Authorization": "Bearer not-a-real-token"},
    )

    assert response.status_code == 401
