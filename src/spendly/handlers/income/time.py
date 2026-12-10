from datetime import date
from persiantools.jdatetime import JalaliDate
from telethon import events
from spendly.keyboards.expence import confirm_income_keyboard, description_keyboard
from spendly.keyboards.time import build_hour_keyboard, build_minute_keyboard
from spendly.services.income_service import get_income, update_income
from spendly.utils.amount_formatter import format_amount


def build_income_confirmation_message(income):

    transaction_date = date.fromisoformat(
        income.get("date")
    )

    jalali_date = JalaliDate.to_jalali(
        transaction_date.year,
        transaction_date.month,
        transaction_date.day,
    )

    formatted_date = jalali_date.strftime("%Y/%m/%d")

    description = income.get("description") or "بدون توضیحات"

    return (
        "🧾 **بررسی نهایی درآمد**\n\n"
        f"💰 مبلغ: {format_amount(income.get('amount'))} تومان\n\n"
        f"📅 تاریخ: {formatted_date}\n\n"
        f"🕒 ساعت: {income.get('time')}\n\n"
        f"📝 بابت: {description}\n\n"
        "آیا اطلاعات بالا صحیح است؟"
    )
    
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
            await update_income(user_id, "step", "description")

            await event.edit(
                "📝 درآمد بابت چی بود؟",
                buttons=description_keyboard(prefix="income"),
            )

            await event.answer()
            return
        
    
    # Skip income description
    @client.on(events.CallbackQuery(
        pattern=rb"^income:skip_description$",
        func=lambda e: e.is_private
    ))
    async def skip_income_description_handler(event):

        user_id = event.sender_id
        income = await get_income(user_id)

        if not income or income["step"] != "description":
            await event.answer(
                "این عملیات دیگر معتبر نیست.",
                alert=True
            )
            return

        await update_income(user_id, "description", None)
        await update_income(user_id, "step", "confirm")

        income = await get_income(user_id)

        await event.edit(
            build_income_confirmation_message(income),
            buttons=confirm_income_keyboard(),
        )

        await event.answer()
