"""Початкова ініціалізація базових акаунтів адміністраторів.

Публічної реєстрації на сайті немає, тож перший доступ до адмін-панелі
мають отримати три базові акаунти:
    - Голова Студради;
    - Голова ІТ-комітету;
    - загальний акаунт факультету.

Їхні email і паролі задаються в ``.env`` (див. ``INIT_ADMIN_*`` у ``config.py``).
Функція ``init_base_admins`` викликається при кожному старті застосунку
(``lifespan`` у ``main.py``) і працює ідемпотентно:
    - якщо акаунта з таким email ще немає — створює його;
    - якщо вже є — нічого не змінює (зокрема НЕ перезаписує пароль, який
      адміністратор міг уже змінити, і не вмикає деактивований акаунт).

Якщо базовий акаунт видалити через ``DELETE /admins/{id}``, при наступному
перезапуску він буде створений знову з паролем із ``.env``. Це навмисно:
так доступ до адмінки неможливо втратити повністю. Щоб базовий акаунт
більше не з'являвся, приберіть його змінні з ``.env``.
"""

import logging
from dataclasses import dataclass

from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from config import Settings, settings
from crud.user import DuplicateEmailError, create_user
from database import SessionLocal
from schemas.user import AdminCreate

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class BaseAdmin:
    """Опис одного базового акаунта.

    Атрибути:
        full_name: Посада, яка зберігається в ``users.full_name``.
        role: Роль, яка зберігається в ``users.role``.
        email_setting: Назва змінної оточення з email.
        password_setting: Назва змінної оточення з паролем.
    """

    full_name: str
    role: str
    email_setting: str
    password_setting: str


BASE_ADMINS: tuple[BaseAdmin, ...] = (
    BaseAdmin(
        full_name="Голова Студради",
        role="chair",
        email_setting="INIT_ADMIN_CHAIR_EMAIL",
        password_setting="INIT_ADMIN_CHAIR_PASSWORD",
    ),
    BaseAdmin(
        full_name="Голова ІТ-комітету",
        role="it_head",
        email_setting="INIT_ADMIN_IT_HEAD_EMAIL",
        password_setting="INIT_ADMIN_IT_HEAD_PASSWORD",
    ),
    BaseAdmin(
        full_name="Загальний акаунт факультету",
        role="faculty",
        email_setting="INIT_ADMIN_FACULTY_EMAIL",
        password_setting="INIT_ADMIN_FACULTY_PASSWORD",
    ),
)


def _describe_errors(exc: ValidationError) -> str:
    """Коротко описує помилки валідації БЕЗ введених значень.

    Стандартний текст ``ValidationError`` містить ``input_value`` — тобто
    сам пароль. Щоб пароль ніколи не потрапив у логи, беремо лише назву
    поля і причину.
    """
    return "; ".join(
        f"{'.'.join(str(part) for part in error['loc'])}: {error['msg']}"
        for error in exc.errors(include_input=False)
    )


async def ensure_base_admins(db: AsyncSession, config: Settings = settings) -> list[str]:
    """Створює відсутні базові акаунти і повертає список email, які були створені.

    Для кожного акаунта з ``BASE_ADMINS``:
        - якщо email або пароль не задано — пропускає з попередженням у лозі;
        - якщо email або пароль некоректні (ті самі правила, що й у
          ``POST /admins``: формат email, пароль від 8 символів) — пропускає
          з попередженням, щоб не створити акаунт зі слабким паролем;
        - якщо той самий email у ``.env`` вказано для кількох базових акаунтів —
          створює лише перший, а для решти пише попередження (найімовірніше,
          це помилка копіювання в ``.env``);
        - якщо адміністратор з таким email уже є в базі — нічого не робить
          (``create_user`` сам перевіряє наявність email і підіймає
          ``DuplicateEmailError``, тож окремий запит перед ним не потрібен);
        - інакше створює активного адміністратора з посадою та роллю.

    Повторний виклик безпечний: вдруге нічого не створиться.
    """
    created: list[str] = []
    seen_emails: dict[str, str] = {}
    for admin in BASE_ADMINS:
        email = getattr(config, admin.email_setting)
        password = getattr(config, admin.password_setting)
        if not email or not password:
            logger.warning(
                "Базовий акаунт «%s» не створено: не задано %s або %s",
                admin.full_name,
                admin.email_setting,
                admin.password_setting,
            )
            continue

        try:
            data = AdminCreate(
                email=email,
                password=password,
                full_name=admin.full_name,
                role=admin.role,
            )
        except ValidationError as exc:
            logger.warning(
                "Базовий акаунт «%s» не створено: некоректні дані в .env (%s)",
                admin.full_name,
                _describe_errors(exc),
            )
            continue

        if data.email in seen_emails:
            logger.warning(
                "Базовий акаунт «%s» не створено: email %s уже вказано для «%s» у .env",
                admin.full_name,
                data.email,
                seen_emails[data.email],
            )
            continue
        seen_emails[data.email] = admin.full_name

        try:
            await create_user(
                db,
                email=data.email,
                password=data.password,
                full_name=data.full_name,
                role=data.role,
            )
        except DuplicateEmailError:
            continue
        created.append(data.email)
        logger.info("Створено базовий акаунт «%s» (%s)", admin.full_name, data.email)

    return created


async def init_base_admins() -> None:
    """Точка входу для ``lifespan``: відкриває сесію БД і створює базові акаунти.

    Будь-яка помилка (база недоступна, міграції ще не застосовані тощо)
    лише логується і не зупиняє запуск застосунку: сайт має піднятися,
    а ``/health`` покаже стан бази.
    """
    try:
        async with SessionLocal() as db:
            await ensure_base_admins(db)
    except Exception:
        logger.exception("Не вдалося ініціалізувати базові акаунти адміністраторів")
