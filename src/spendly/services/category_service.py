from sqlalchemy.ext.asyncio import AsyncSession

from spendly.repositories.category import (
    create_category as create_category_db,
    get_user_categories as get_user_categories_db,
    get_category_by_id as get_category_by_id_db,
)


async def create_category(
    session: AsyncSession,
    user_id: int,
    name: str,
):
    name = name.strip()

    if not name:
        raise ValueError("Category name cannot be empty.")

    if len(name) > 50:
        raise ValueError("Category name cannot exceed 50 characters.")

    categories = await get_user_categories_db(session, user_id)

    if any(category.name.casefold() == name.casefold() for category in categories):
        raise ValueError("Category already exists.")

    return await create_category_db(
        session=session,
        user_id=user_id,
        name=name,
    )


async def get_user_categories(
    session: AsyncSession,
    user_id: int,
):
    return await get_user_categories_db(session, user_id)


async def get_category_by_id(
    session: AsyncSession,
    category_id: int,
    user_id: int,
):
    return await get_category_by_id_db(
        session=session,
        category_id=category_id,
        user_id=user_id,
    )
    
async def create_default_categories(
    session: AsyncSession,
    user_id: int,
):
    default_categories = [
        "خوراک",
        "حمل‌ونقل",
        "خرید",
        "قبوض و خدمات",
        "سایر",
    ]

    created_categories = []

    for name in default_categories:
        category = await create_category_db(
            session=session,
            user_id=user_id,
            name=name,
            is_default=True,
        )

        created_categories.append(category)

    return created_categories
