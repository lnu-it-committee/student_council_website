"""Середовище запуску міграцій Alembic.

Цей файл Alembic виконує при кожній команді (``upgrade``, ``downgrade``,
``revision --autogenerate`` тощо). Що тут налаштовано:

    - Рядок підключення береться з ``settings.DATABASE_URL`` (``config.py``),
      тобто з тієї самої змінної оточення ``DATABASE_URL``, що й у FastAPI.
      В ``alembic.ini`` URL бази навмисно немає — щоб не дублювати його
      і не закомітити пароль у репозиторій.
    - ``Base`` імпортується з пакета ``models`` (а не з ``database``): так
      гарантовано підвантажуються всі моделі, і ``target_metadata = Base.metadata``
      дає Alembic змогу порівняти моделі з реальною базою і автоматично
      згенерувати міграцію (``--autogenerate``).
    - Міграції виконуються через асинхронний драйвер ``asyncpg`` — той самий,
      що використовує застосунок, тож окремий синхронний драйвер не потрібен.
"""

import asyncio
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import create_async_engine

from alembic import context
from config import settings
from models import Base

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name, disable_existing_loggers=False)

target_metadata = Base.metadata

DATABASE_URL = str(settings.DATABASE_URL)


def run_migrations_offline() -> None:
    """Запуск міграцій в offline-режимі (``alembic upgrade head --sql``).

    Не підключається до бази, а лише виводить SQL-скрипт міграції.
    Корисно, щоб переглянути, який саме SQL виконається, або передати
    скрипт адміністратору бази.
    """
    context.configure(
        url=DATABASE_URL,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    """Виконує міграції на вже відкритому з'єднанні.

    ``compare_type=True`` — під час autogenerate Alembic помічатиме також
    зміну типу колонки (напр. ``VARCHAR(255)`` → ``TEXT``), а не лише
    додавання/видалення колонок.
    """
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """Створює асинхронний engine і запускає міграції через нього.

    ``NullPool`` — з'єднання не кешуються: міграція — разова операція,
    пул з'єднань тут не потрібен, і після завершення нічого не «висить».
    """
    connectable = create_async_engine(DATABASE_URL, poolclass=pool.NullPool)

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def run_migrations_online() -> None:
    """Запуск міграцій в online-режимі — зі справжнім підключенням до бази."""
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
