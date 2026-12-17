from telethon import events

from spendly.keyboards.income import description_keyboard
from spendly.services.category_service import get_category_by_id
from spendly.database.connection import  async_session
from spendly.repositories.user import get_or_create_user
from spendly.services.income_service import get_income, update_income


def category_income_register(client):

    @client.on(events.CallbackQuery(
        pattern=rb"^category:(\d+)$"
    ))
    async def select_category(event):
        user_id = event.sender_id
        income = await get_income(user_id)

        if income and income["step"] == "category":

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


                await update_income(
                    user_id=user_id,
                    key="category_id",
                    value=category.id
                )

                await update_income(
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