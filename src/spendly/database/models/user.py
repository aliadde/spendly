from datetime import datetime

from sqlalchemy import Integer, BigInteger, String, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from spendly.database.base import Base


class Users(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    telegram_id: Mapped[int] = mapped_column(
        BigInteger,
        unique=True,
        nullable=False,
        index=True,
    )

    username: Mapped[str | None] = mapped_column(
        String,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
    )

    transactions: Mapped[list["Transactions"]] = relationship(
        back_populates="users",
        cascade="all, delete-orphan",
    )

    categories: Mapped[list["Categories"]] = relationship(
        back_populates="users",
        cascade="all, delete-orphan",
    )
