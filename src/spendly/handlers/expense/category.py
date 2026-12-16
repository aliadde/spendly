from telethon import events

from spendly.keyboards.expence import description_keyboard
from spendly.repositories.user import get_or_create_user, get_user_by_telegram_id
from spendly.services.category_service import get_category_by_id
from spendly.database.connection import  async_session
from spendly.services.expense_service import get_expense, update_expense


def category_expense_register(client):

    @client.on(events.CallbackQuery(
        pattern=rb"^category:(\d+)$"
    ))
    async def select_category(event):
        user_id = event.sender_id
        expense = await get_expense(user_id)

        if expense and expense["step"] == "category":
                
            category_id = int(event.pattern_match.group(1))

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
                
                # store and update step
                expense = await get_expense(user_id=user.id)

                await update_expense(
                    user_id=user_id,
                    key="category_id",
                    value=category.id
                )

                await update_expense(
                    user_id=user_id,
                    key="step",
                    value="description"
                )
                
                await event.edit(
                    f"دسته‌بندی «{category.name}» انتخاب شد."
                )
                await event.respond(
                    "📝 هزینه بابت چی بود؟",
                    buttons=description_keyboard(),
                )