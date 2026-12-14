
from datetime import date, time

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from spendly.database.models import Transaction, TransactionType


async def get_transaction_type(
    session: AsyncSession,
    name: str,
) -> TransactionType | None:

    result = await session.execute(
        select(TransactionType).where(
            TransactionType.name == name
        )
    )

    return result.scalar_one_or_none()


async def create_transaction(
    session: AsyncSession,
    user_id: int,
    type_name: str,
    amount: int,
    transaction_date: date,
    transaction_time: time,
    description: str | None = None,
) -> Transaction:

    transaction_type = await get_transaction_type(
        session,
        type_name,
    )

    if transaction_type is None:
        raise ValueError(f"Unknown transaction type: {type_name}")

    transaction = Transaction(
        user_id=user_id,
        type_id=transaction_type.id,
        amount=amount,
        date=transaction_date,
        time=transaction_time,
        description=description,
    )

    session.add(transaction)
    await session.flush()

    return transaction
