from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from spendly.database.base import Base


class TransactionTypes(Base):
    __tablename__ = "type"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    name: Mapped[str] = mapped_column(
        String,
        unique=True,
        nullable=False,
    )

    transactions: Mapped[list["Transactions"]] = relationship(
        back_populates="transaction_types",
    )
