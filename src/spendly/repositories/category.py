from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from spendly.database.models import Categories


async def create_category(
    session: AsyncSession,
    user_id: int,
    name: str,
    is_default: bool = False,
) -> Categories | None:

    result = await session.execute(
        select(Categories).where(
            Categories.user_id == user_id,
            Categories.name == name,
        )
    )

    existing_category = result.scalar_one_or_none()

    if existing_category:
        return None

    category = Categories(
        user_id=user_id,
        name=name,
        is_default=is_default,
    )

    session.add(category)
    await session.flush()

    return category


async def get_user_categories(
    session: AsyncSession,
    user_id: int,
) -> list[Categories]:

    result = await session.execute(
        select(Categories)
        .where(Categories.user_id == user_id)
        .order_by(Categories.id)
    )

    return list(result.scalars().all())


async def get_category_by_id(
    session: AsyncSession,
    category_id: int,
    user_id: int,
) -> Categories | None:

    result = await session.execute(
        select(Categories).where(
            Categories.id == category_id,
            Categories.user_id == user_id,
        )
    )

    return result.scalar_one_or_none()