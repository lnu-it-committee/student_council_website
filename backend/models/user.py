"""Модель адміністратора сайту (таблиця ``users``).

На сайті студради немає реєстрації звичайних студентів — таблиця ``users``
зберігає виключно облікові записи адміністраторів (Голова Студради,
Голова ІТ-комітету, загальний акаунт факультету та додані адміністратори),
які мають право керувати контентом через адмін-панель.
"""

from sqlalchemy import Boolean, CheckConstraint, String
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class User(Base):
    """Обліковий запис адміністратора (таблиця ``users``).

    Атрибути:
        id: Первинний ключ.
        email: Унікальна електронна пошта для входу в адмін-панель (індексована).
        hashed_password: Хеш пароля (``bcrypt``), відкритий пароль ніколи не зберігається.
        full_name: Ім'я або назва посади (напр. «Голова Студради»), опціонально.
        role: Роль або комітет адміністратора, опціонально.
        is_active: Прапорець активності акаунту (неактивні не можуть увійти).
    """

    __tablename__ = "users"
    __table_args__ = (CheckConstraint("email = lower(email)", name="ck_users_email_lower"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    full_name: Mapped[str | None] = mapped_column(String(255))
    role: Mapped[str | None] = mapped_column(String(100))
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default="true",
    )

    def __repr__(self) -> str:
        """Короткий опис запису адміністратора для логів і налагодження."""
        return f"<User id={self.id} email={self.email!r} is_active={self.is_active}>"
