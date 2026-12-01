# Backend (FastAPI + SQLAlchemy + Alembic)

## Структура
```text
backend/
├── main.py              # FastAPI-застосунок, middleware, ендпоінти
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
