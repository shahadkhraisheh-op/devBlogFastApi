from sqlalchemy import String, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint(
            "role IN ('admin', 'user')",
            name="valid_user_role"
        ),
        CheckConstraint(
            "status IN ('pending', 'approved', 'rejected')",
            name="valid_user_status"
        ),
        CheckConstraint(
            "status != 'approved' OR role IS NOT NULL",
            name="approved_user_requires_role"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(
        String(254),
        unique=True,
        index=True
    )
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True
    )
    status: Mapped[str] = mapped_column(
        String(20),
        default="pending",
        server_default="pending"
    )