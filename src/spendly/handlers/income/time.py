from datetime import date
from persiantools.jdatetime import JalaliDate
from telethon import events
from spendly.keyboards.expence import confirm_income_keyboard, description_keyboard
from spendly.keyboards.time import build_hour_keyboard, build_minute_keyboard
from spendly.services.income_service import get_income, update_income
from spendly.utils.amount_formatter import format_amount
from spendly.keyboards.category import category_keyboard
from spendly.repositories.user import get_or_create_user
from spendly.repositories.category import get_user_categories
from spendly.database.connection import  async_session


def time_income_register(client):
    # Handle income time selection
    @client.on(events.CallbackQuery(
        pattern=rb"^income_time:",
        func=lambda e: e.is_private
    ))
    async def income_time_handler(event):

        user_id = event.sender_id
        income = await get_income(user_id)

        if not income or income["step"] not in ("time", "minute"):
            await event.answer(
                "این مرحله دیگر فعال نیست.",
                alert=True
            )
            return

        data = event.data.decode().split(":")
        action = data[1]

        if action == "hour" and income["step"] != "time":
            await event.answer(
                "ابتدا باید ساعت را انتخاب کنی.",
                alert=True
            )
            return

        if action == "minute" and income["step"] != "minute":
            await event.answer(
                "ابتدا باید ساعت را انتخاب کنی.",
                alert=True
            )
            return

        # User selected an hour
        if action == "hour":

            hour = int(data[2])

            await update_income(user_id, "hour", hour)
            await update_income(user_id, "step", "minute")

            await event.edit(
                f"🕒 ساعت انتخاب‌شده: {hour:02d}\n\n"
                "حالا دقیقه را انتخاب کن:",
                buttons=build_minute_keyboard(
                    hour,
                    prefix="income_time"
                )
            )

            await event.answer()
            return

        # Return to hour selection
        if action == "back":

            await update_income(user_id, "step", "time")

            await event.edit(
                "🕒 ساعت موردنظرت را انتخاب کن:",
                buttons=build_hour_keyboard(
                    prefix="income_time"
                )
            )

            await event.answer()
            return

        # User selected a minute
        if action == "minute":

            hour = int(data[2])
            minute = int(data[3])

            selected_time = f"{hour:02d}:{minute:02d}"

            await update_income(user_id, "time", selected_time)
            await update_income(user_id, "step", "category")

            sender = await event.get_sender()

            async with async_session() as session:

                # get or create user from db
                user = await get_or_create_user(
                    session=session,
                    telegram_id=event.sender_id,
                    username=sender.username,
                )

                user_categories = await get_user_categories(
                    session=session,
                    user_id=user.id,
                )


            # getting categories of user
            await event.edit(
                "⭕ دسته بندی مورد نظرتون رو انتخاب کنید",
                buttons=category_keyboard(categories=user_categories),
            )

            await event.answer()
            return
