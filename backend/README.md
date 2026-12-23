# Backend (FastAPI + SQLAlchemy + Alembic)

## Структура
```text
backend/
├── main.py              # FastAPI-застосунок, middleware, ендпоінти
├── tests/               # Інтеграційні тести (pytest)
├── config.py            # Налаштування зі змінних оточення (.env)
├── database.py          # Async engine, сесії, Base для моделей
├── core/                # Безпека, логування, rate limiting та обробка помилок
│   ├── errors.py        # Маскування секретних полів у 422-відповідях
│   ├── init_admins.py   # Створення базових акаунтів адмінів при старті
│   ├── logging_setup.py # Налаштування логування (приглушення httpx/httpcore)
│   ├── rate_limit.py    # Sliding-window rate limiter для публічних ендпоінтів
│   └── security.py      # bcrypt та PyJWT-токени
├── crud/                # Репозиторії та логіка взаємодії з БД
│   ├── documents.py     # CRUD документів
│   ├── feedback.py      # CRUD звернень студентів
│   ├── member.py        # CRUD команди та комітетів
│   ├── news.py          # CRUD та дедуплікація новин і подій
│   └── user.py          # CRUD адміністраторів
├── models/              # SQLAlchemy-моделі (таблиці БД)
│   ├── document.py      # Офіційні документи (таблиця documents)
│   ├── feedback.py      # Звернення студентів (таблиця feedback)
│   ├── member.py        # Учасники Студради (таблиця members)
│   ├── news.py          # Новини та анонси подій (таблиця news)
│   └── user.py          # Адміністратори сайту (таблиця users)
├── routers/             # HTTP-роутери FastAPI
│   ├── admins.py        # Ендпоінти /admins (керування адмінами)
│   ├── auth.py          # POST /auth/login та get_current_user
│   ├── dependencies.py  # Спільні FastAPI-залежності (DbSession, пагінація, ID)
│   ├── documents.py     # Ендпоінти /documents
│   ├── feedback.py      # Ендпоінти /feedback
│   ├── members.py       # Ендпоінти /members
│   └── news.py          # Ендпоінти /news
├── schemas/             # Pydantic-схеми запитів і відповідей
│   ├── common.py        # Спільні валідатори (URL, нульові байти, межі int32)
│   ├── document.py      # DocumentCreate, DocumentResponse
│   ├── feedback.py      # FeedbackCreate, FeedbackResponse, FeedbackUpdate
│   ├── member.py        # MemberCreate, MemberUpdate, MemberResponse
│   ├── news.py          # NewsCreate, NewsResponse
│   └── user.py          # LoginRequest, TokenResponse, UserResponse, AdminCreate
├── services/            # Зовнішні інтеграції
│   ├── news_sync.py     # RSS/Telegram-парсинг і дедуплікація новин
│   └── telegram_notify.py # Сповіщення про звернення в Telegram
├── alembic.ini          # Конфіг Alembic
└── alembic/
    ├── env.py           # Підключення Alembic до БД і моделей
    └── versions/        # Файли міграцій
```

## Адміністратори

Публічної реєстрації немає. Доступ до адмін-панелі спочатку мають три **базові акаунти**, які створюються автоматично при старті бекенду з даних `backend/.env`:

| Акаунт | Змінні в `.env` |
|---|---|
| Голова Студради | `INIT_ADMIN_CHAIR_EMAIL`, `INIT_ADMIN_CHAIR_PASSWORD` |
| Голова ІТ-комітету | `INIT_ADMIN_IT_HEAD_EMAIL`, `INIT_ADMIN_IT_HEAD_PASSWORD` |
| Загальний акаунт факультету | `INIT_ADMIN_FACULTY_EMAIL`, `INIT_ADMIN_FACULTY_PASSWORD` |

- Акаунт створюється, лише якщо такого email ще немає в таблиці `users`. Наявні акаунти (і їхні паролі) не змінюються.
- Акаунт без email або пароля (або з некоректним email чи паролем коротшим за 8 символів) не створюється — у лог пишеться попередження. Те саме, якщо один email вказано для кількох базових акаунтів: створюється лише перший.
- Повідомлення про створені й пропущені акаунти видно в лозі бекенду при старті (рівень `INFO`/`WARNING`).
- У Docker змінні `INIT_ADMIN_*` читаються з `backend/.env`, бо ця папка примонтована в контейнер. Через `environment:` у `docker-compose.yml` вони не передаються. **Перед деплоєм обов'язково замініть приклади `change-me-*` з `.env.example` на справжні паролі.**
- Якщо видалити базовий акаунт, після перезапуску він з'явиться знову. Щоб цього не було — приберіть його змінні з `.env`.

Далі будь-який адмін керує іншими через адмін-панель або API (усі ендпоінти потребують JWT-токена):

| Метод | Шлях | Що робить |
|---|---|---|
| `GET` | `/admins` | Список адміністраторів |
| `POST` | `/admins` | Додати адміна: `{"email": "...", "password": "..."}` + опціонально `full_name`, `role`. Пароль — від 8 символів (не самі пробіли) і до 72 байтів. Дублікат email → `409` |
| `DELETE` | `/admins/{id}` | Видалити адміна. Видалити себе не можна → `400` |

## Синхронізація новин

Бекенд під час старту та далі кожні `NEWS_SYNC_INTERVAL_MINUTES` хвилин
завантажує до п'яти останніх публікацій з RSS факультету
(`WP_FEED_URL`, за замовчуванням `https://ami.lnu.edu.ua/feed`) і до п'яти
текстових дописів із публічної стрічки Telegram (`TELEGRAM_CHANNEL`).
Для RSS-публікацій бекенд також намагається отримати повний текст та зображення
зі сторінки поста; якщо сторінка тимчасово недоступна, використовує опис із RSS.
Помилка одного джерела не перериває синхронізацію другого.

Дедуплікація за зовнішнім ID, хешем вмісту та схожістю тексту не дає створювати
повторні записи. `POST /news/sync` запускає синхронізацію вручну й потребує JWT.
`GET /news` повертає збережені записи з API-пагінацією (типово до 50 за запит);
сторінка новин показує отриманий список, а головна — лише три найновіші.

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

Інтеграційні тести лежать у `backend/tests/` і перевіряють API на справжній базі PostgreSQL: `/health`, вхід в адмінку (`/auth/login`), адмінів (`/admins`), новини (`/news`), документи (`/documents`), команду (`/members`), звернення (`/feedback` + Telegram), а також валідацію конфігурації безпеки та маскування помилок.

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
