from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from spendly.database.models import Users


async def get_user_by_telegram_id(
    session: AsyncSession,
    telegram_id: int,
) -> Users | None:

    result = await session.execute(
        select(Users).where(Users.telegram_id == telegram_id)
    )

    return result.scalar_one_or_none()


async def create_user(
    session: AsyncSession,
    telegram_id: int,
    username: str | None = None,
) -> Users:

    from spendly.services.category_service import create_default_categories

    user = Users(
        telegram_id=telegram_id,
        username=username,
    )
    session.add(user)
    await session.flush()
    
    await create_default_categories(
        session=session,
        user_id=user.id
    )

    return user


async def get_or_create_user(
    session: AsyncSession,
    telegram_id: int,
    username: str | None = None,
) -> Users:

    user = await get_user_by_telegram_id(
        session,
        telegram_id,
    )

    if user is not None:
        return user

    return await create_user(
        session,
        telegram_id,
        username,
    )
