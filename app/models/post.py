from datetime import datetime
from typing import TYPE_CHECKING
from sqlalchemy import String, Text, ForeignKey, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

if TYPE_CHECKING:
    from app.models.author import Author
    from app.models.category import Category


class Post(Base):
    __tablename__ = "posts"

    id: Mapped[int] = mapped_column(primary_key=True)

    title: Mapped[str] = mapped_column(String(120))

    body: Mapped[str] = mapped_column(Text)

    author_id: Mapped[int] = mapped_column(
        ForeignKey("authors.id"),
        index=True
    )

    category_id: Mapped[int] = mapped_column(
        ForeignKey("categories.id"),
        index=True
    )

    cover_image: Mapped[str | None] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    author: Mapped["Author"] = relationship(
        back_populates="posts"
    )

    category: Mapped["Category"] = relationship(
        back_populates="posts"
    )