from sqlalchemy import select

from spendly.database.base import Base
from spendly.database.connection import engine, async_session
from spendly.database.models import TransactionTypes


async def initialize_database():
    # Create all database tables
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    # Insert default transaction types
    async with async_session() as session:
        result = await session.execute(
            select(TransactionTypes)
        )

        existing_types = {
            transaction_type.name
            for transaction_type in result.scalars().all()
        }

        default_types = ["expense", "income"]

        for name in default_types:
            if name not in existing_types:
                session.add(TransactionTypes(name=name))

        await session.commit()


async def close_database():
    await engine.dispose()
