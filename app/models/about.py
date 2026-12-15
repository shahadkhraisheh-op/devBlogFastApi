from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


class About(Base):
    __tablename__ = "about"

    id: Mapped[int] = mapped_column(primary_key=True)

    title: Mapped[str] = mapped_column(String(120))

    description: Mapped[str] = mapped_column(Text)

    mission: Mapped[str] = mapped_column(Text)

    review_note: Mapped[str] = mapped_column(Text)