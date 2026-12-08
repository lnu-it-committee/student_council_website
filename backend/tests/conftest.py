"""Спільні фікстури для інтеграційних тестів бекенду.

Як це працює:
    1. Тести ходять в окрему тестову базу PostgreSQL, адреса якої береться
       зі змінної ``TEST_DATABASE_URL`` (за замовчуванням
       ``postgresql+asyncpg://postgres:postgres@localhost:5432/student_council_test``).
       Перед імпортом застосунку вона підставляється в ``DATABASE_URL``,
       тож тести ніколи не чіпають робочу базу з ``.env``.
    2. Захист від випадкового стирання даних: назва тестової бази має
       містити ``test``, інакше запуск одразу зупиняється.
    3. Якщо тестової бази ще немає — вона створюється автоматично, і на неї
       накочуються всі міграції Alembic (``alembic upgrade head``). Тобто
       тести заодно перевіряють, що міграції застосовуються на порожню базу.
    4. Перед кожним тестом усі таблиці очищаються (``TRUNCATE``), тож тести
       не залежать один від одного і від порядку запуску.
    5. HTTP-запити йдуть напряму в FastAPI через ``httpx.ASGITransport`` —
       без запуску uvicorn і без мережі.

Усі async-тести й фікстури працюють в одному event loop на всю сесію
(налаштування ``asyncio_default_*_loop_scope`` у ``pyproject.toml``): пул
з'єднань ``asyncpg`` у ``database.engine`` прив'язаний до loop, у якому
створений, і з окремим loop на кожен тест падав би з помилкою.
"""

import asyncio
import os
from collections.abc import AsyncGenerator
from pathlib import Path

import asyncpg
import httpx
import pytest
from sqlalchemy.engine import make_url

DEFAULT_TEST_DATABASE_URL = (
    "postgresql+asyncpg://postgres:postgres@localhost:5432/student_council_test"
)
BACKEND_DIR = Path(__file__).resolve().parents[1]

ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "admin-password-1"


def pytest_configure(config: pytest.Config) -> None:
    """Підставляє тестову базу в ``DATABASE_URL`` ще до імпорту застосунку.

    ``config.py`` читає налаштування в момент першого імпорту, тому змінну
    треба виставити тут — pytest викликає цей хук раніше, ніж збирає тести.
    """
    test_url = os.environ.get("TEST_DATABASE_URL", DEFAULT_TEST_DATABASE_URL)
    database = make_url(test_url).database or ""
    if "test" not in database:
        pytest.exit(
            f"TEST_DATABASE_URL має вказувати на тестову базу (назва містить 'test'), "
            f"а не на '{database}'. Тести очищають таблиці перед кожним запуском.",
            returncode=2,
        )
    os.environ["DATABASE_URL"] = test_url


async def _create_database_if_missing(url: str) -> None:
    """Створює тестову базу, якщо її ще немає (підключається до службової бази ``postgres``)."""
    parsed = make_url(url)
    connection = await asyncpg.connect(
        user=parsed.username,
        password=parsed.password,
        host=parsed.host,
        port=parsed.port,
        database="postgres",
    )
    try:
        exists = await connection.fetchval(
            "SELECT 1 FROM pg_database WHERE datname = $1",
            parsed.database,
        )
        if not exists:
            await connection.execute(f'CREATE DATABASE "{parsed.database}"')
    finally:
        await connection.close()


@pytest.fixture(scope="session", autouse=True)
def _migrated_database() -> None:
    """Один раз на сесію: створює тестову базу і застосовує всі міграції Alembic.

    Фікстура синхронна навмисно: ``alembic/env.py`` сам запускає
    ``asyncio.run``, а це неможливо всередині вже запущеного event loop.
    """
    from alembic.config import Config

    from alembic import command

    asyncio.run(_create_database_if_missing(os.environ["DATABASE_URL"]))
    command.upgrade(Config(str(BACKEND_DIR / "alembic.ini")), "head")


@pytest.fixture(autouse=True)
async def _clean_tables(_migrated_database: None) -> AsyncGenerator[None, None]:
    """Перед кожним тестом очищає всі таблиці застосунку (крім ``alembic_version``).

    ``RESTART IDENTITY`` скидає лічильники ``id``, ``CASCADE`` — залежні записи.
    """
    from sqlalchemy import text

    from database import engine
    from models import Base

    table_names = ", ".join(f'"{table.name}"' for table in Base.metadata.sorted_tables)
    async with engine.begin() as connection:
        await connection.execute(text(f"TRUNCATE {table_names} RESTART IDENTITY CASCADE"))
    yield


@pytest.fixture(scope="session", autouse=True)
async def _dispose_engine() -> AsyncGenerator[None, None]:
    """Наприкінці сесії закриває пул з'єднань застосунку з тестовою базою."""
    yield
    from database import engine

    await engine.dispose()


@pytest.fixture
async def client() -> AsyncGenerator[httpx.AsyncClient, None]:
    """HTTP-клієнт, який надсилає запити напряму у FastAPI-застосунок."""
    from main import app

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as http_client:
        yield http_client


async def create_admin(
    email: str = ADMIN_EMAIL,
    password: str = ADMIN_PASSWORD,
    *,
    is_active: bool = True,
) -> int:
    """Створює адміністратора прямо в базі (з ``bcrypt``-хешем) і повертає його ``id``."""
    from core.security import hash_password
    from database import SessionLocal
    from models.user import User

    async with SessionLocal() as session:
        user = User(email=email, hashed_password=hash_password(password), is_active=is_active)
        session.add(user)
        await session.commit()
        return user.id


@pytest.fixture
def make_admin():
    """Фабрика для тестів, яким потрібен адмін з іншими даними (напр. неактивний).

    Використання: ``admin_id = await make_admin("x@example.com", "password", is_active=False)``.
    """
    return create_admin


@pytest.fixture
async def admin() -> int:
    """Активний адміністратор ``admin@example.com`` у тестовій базі; повертає його ``id``."""
    return await create_admin()


@pytest.fixture
async def auth_headers(client: httpx.AsyncClient, admin: int) -> dict[str, str]:
    """Заголовок ``Authorization: Bearer <токен>``, отриманий через справжній ``/auth/login``."""
    response = await client.post(
        "/auth/login",
        json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD},
    )
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}
