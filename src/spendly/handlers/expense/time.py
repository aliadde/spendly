from telethon import events
from spendly.keyboards.expence import description_keyboard
from spendly.keyboards.time import build_hour_keyboard, build_minute_keyboard
from spendly.services.expense_service import get_expense, update_expense


def time_expense_register(client):
    # Handle time selection
    @client.on(events.CallbackQuery(
        pattern=rb"^time:",
        func=lambda e: e.is_private
    ))
    async def time_expense_handler(event):

        user_id = event.sender_id
        expense = await get_expense(user_id)

        if not expense or expense["step"] not in ("time", "minute"):
            await event.answer(
                "این مرحله دیگر فعال نیست.",
                alert=True
            )
            return

        data = event.data.decode().split(":")
        action = data[1]

        
        if action == "hour" and expense["step"] != "time":
            await event.answer("ابتدا باید ساعت را انتخاب کنی.", alert=True)
            return

        if action == "minute" and expense["step"] != "minute":
            await event.answer("ابتدا باید ساعت را انتخاب کنی.", alert=True)
            return

        # User selected an hour
        if action == "hour":

            hour = int(data[2])

            await update_expense(user_id, "hour", hour)
            await update_expense(user_id, "step", "minute")

            await event.edit(
                f"🕒 ساعت انتخاب‌شده: {hour:02d}\n\n"
                "حالا دقیقه را انتخاب کن:",
                buttons=build_minute_keyboard(hour)
            )

            await event.answer()
            return

        # Return to hour selection
        if action == "back":

            await update_expense(user_id, "step", "time")

            await event.edit(
                "🕒 ساعت موردنظرت را انتخاب کن:",
                buttons=build_hour_keyboard()
            )

            await event.answer()
            return

        # User selected a minute
        if action == "minute":

            hour = int(data[2])
            minute = int(data[3])

            selected_time = f"{hour:02d}:{minute:02d}"

            await update_expense(user_id, "time", selected_time)
            await update_expense(user_id, "step", "description")

            
            await event.edit(
                "📝 هزینه بابت چی بود؟",
                buttons=description_keyboard(),
            )
        
            await event.answer()
            return
