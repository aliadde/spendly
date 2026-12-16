from telethon import events

from spendly.keyboards.expence import description_keyboard
from spendly.repositories.user import get_or_create_user, get_user_by_telegram_id
from spendly.services.category_service import get_category_by_id
from spendly.database.connection import  async_session


def category_register(client):

    @client.on(events.CallbackQuery(
        pattern=rb"^category:(\d+)$"
    ))
    async def select_category(event):

        category_id = int(event.pattern_match.group(1))
        telegram_id = event.sender_id

    
        sender = await event.get_sender()
        
        async with async_session() as session:

            # get or create user from db
            user = await get_or_create_user(
                session=session,
                telegram_id=event.sender_id,
                username=sender.username,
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
            await event.respond(
                "📝 هزینه بابت چی بود؟",
                buttons=description_keyboard(),
            )