from telethon import events

from spendly.repositories.user import get_user_by_telegram_id
from spendly.services.category_service import get_category_by_id


def category_handler(client, session_factory):

    @client.on(events.CallbackQuery(
        pattern=rb"^category:(\d+)$"
    ))
    async def select_category(event):

        category_id = int(event.pattern_match.group(1))
        telegram_id = event.sender_id

        async with session_factory() as session:

            user = await get_user_by_telegram_id(
                session=session,
                telegram_id=telegram_id,
            )

            if user is None:
                await event.answer(
                    "کاربر پیدا نشد.",
                    alert=True,
                )
                return

            category = await get_category_by_id(
                session=session,
                category_id=category_id,
                user_id=user.id,
            )

            if category is None:
                await event.answer(
                    "این دسته‌بندی معتبر نیست.",
                    alert=True,
                )
                return

            await event.edit(
                f"دسته‌بندی «{category.name}» انتخاب شد."
            )