# Backend (FastAPI + SQLAlchemy + Alembic)

## Структура
```text
backend/
├── main.py              # FastAPI-застосунок, middleware, ендпоінти
├── tests/               # Інтеграційні тести (pytest)
├── config.py            # Налаштування зі змінних оточення (.env)
├── database.py          # Async engine, сесії, Base для моделей
├── core/                # Безпека, хешування паролів і JWT
│   └── security.py      # bcrypt та PyJWT-токени
├── crud/                # Репозиторії та логіка взаємодії з БД
│   └── news.py          # CRUD та дедуплікація новин і подій
├── models/              # SQLAlchemy-моделі (таблиці БД)
│   ├── news.py          # Новини та анонси подій (таблиця news)
│   └── user.py          # Адміністратори сайту (таблиця users)
├── routers/             # HTTP-роутери FastAPI
│   ├── auth.py          # POST /auth/login та get_current_user
│   └── news.py          # Ендпоінти /news
├── schemas/             # Pydantic-схеми запитів і відповідей
│   ├── news.py          # NewsCreate, NewsResponse
│   └── user.py          # LoginRequest, TokenResponse, UserResponse
├── alembic.ini          # Конфіг Alembic
└── alembic/
    ├── env.py           # Підключення Alembic до БД і моделей
    └── versions/        # Файли міграцій
```

## Міграції бази даних (Alembic)

Структура бази даних змінюється **лише через міграції** — жодних ручних SQL-запитів.
Alembic бере адресу бази зі змінної `DATABASE_URL` (файл `backend/.env` або змінні оточення), тобто з тих самих налаштувань, що й FastAPI.

### Перший запуск: створити всі таблиці
1. Запустіть PostgreSQL (найпростіше — з кореня репозиторію):
   ```bash
   docker compose up -d postgres
   ```
2. Перевірте `DATABASE_URL` у `backend/.env` (приклад — у `.env.example`).
3. Застосуйте всі міграції:
   ```bash
   cd backend
   alembic upgrade head
   ```
   У порожній базі з'явиться таблиця `news` (і службова таблиця `alembic_version`, де Alembic запам'ятовує поточну версію схеми).

> У Docker (`docker compose up`) міграції запускаються **автоматично** при старті контейнера бекенду — нічого робити не потрібно.

### Я змінив або додав модель — як створити міграцію
1. Опишіть/змініть модель у `backend/models/`.
2. Якщо модель нова — імпортуйте її в `backend/models/__init__.py` (інакше Alembic її не побачить).
3. Згенеруйте міграцію (база має бути запущена і оновлена до `head`):
   ```bash
   alembic revision --autogenerate -m "коротко що змінилось"
   ```
4. **Обов'язково перегляньте** згенерований файл у `alembic/versions/` — autogenerate не завжди розпізнає перейменування колонок і деякі зміни типів.
5. Застосуйте її: `alembic upgrade head`.
6. Закомітьте файл міграції разом зі зміною моделі.

### Корисні команди
| Команда | Що робить |
|---|---|
| `alembic upgrade head` | Застосувати всі нові міграції |
| `alembic downgrade -1` | Відкотити останню міграцію |
| `alembic current` | Показати поточну версію схеми в базі |
| `alembic history` | Список усіх міграцій |
| `alembic check` | Перевірити, чи моделі збігаються з базою (чи не забули міграцію) |
| `alembic upgrade head --sql` | Показати SQL міграцій, не виконуючи його |

## Тести (pytest)

Інтеграційні тести лежать у `backend/tests/` і перевіряють API на справжній базі PostgreSQL: `/health`, вхід в адмінку (`/auth/login`), захист і роботу `POST /news` та `DELETE /news/{id}` (зокрема `409` на дублікат).

### Запуск локально
1. Запустіть PostgreSQL (з кореня репозиторію): `docker compose up -d postgres`.
2. Встановіть залежності для розробки:
   ```bash
   cd backend
   pip install -r requirements-dev.txt
   ```
3. Запустіть тести:
   ```bash
   pytest
   ```

Тести використовують **окрему базу** `student_council_test` (створюється автоматично, на неї накочуються всі міграції), тож ваші локальні дані не постраждають. Інша адреса задається змінною `TEST_DATABASE_URL`, назва бази обов'язково має містити `test` — тести очищають таблиці перед кожним запуском.

### CI
У GitHub Actions (`.github/workflows/lint.yml`) тести запускаються на кожен PR із тестовим сервісом PostgreSQL. Якщо хоч один тест падає — перевірка бекенду стає червоною.

Після тестів CI виконує `alembic check`: якщо модель змінили, а міграцію не створили, перевірка теж впаде. Версія Ruff зафіксована в `requirements-dev.txt`, щоб нове оновлення Ruff не ламало CI несподівано.

### Як додати тест
- Новий файл `tests/test_<що>.py`, функції `async def test_...(client, ...)`.
- Готові фікстури з `tests/conftest.py`: `client` (HTTP-клієнт до застосунку), `admin` (адмін у базі), `auth_headers` (заголовок з JWT-токеном), `make_admin` (адмін з іншими даними, напр. неактивний).
- Константи й допоміжні функції (`ADMIN_EMAIL`, `ADMIN_PASSWORD`, `create_admin`, `set_admin_active`, `delete_admin`) імпортуйте з `tests.helpers`, а не з `conftest.py`.
- `client` не запускає `lifespan` застосунку, тобто startup-логіка з `main.py` у тестах не виконується.
