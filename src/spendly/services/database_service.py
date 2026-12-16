from datetime import date, time

from spendly.database.connection import async_session
from spendly.repositories.user import get_or_create_user
from spendly.repositories.transaction import create_transaction


async def save_transaction(
    telegram_id: int,
    username: str | None,
    type_name: str,
    category_id: int,
    amount: int,
    transaction_date: date,
    transaction_time: time,
    description: str | None = None,
) -> None:

    async with async_session() as session:
        async with session.begin():

            user = await get_or_create_user(
                session=session,
                telegram_id=telegram_id,
                username=username,
            )

            await create_transaction(
                session=session,
                user_id=user.id,
                type_name=type_name,
                category_id=category_id,
                amount=amount,
                transaction_date=transaction_date,
                transaction_time=transaction_time,
                description=description,
            )

