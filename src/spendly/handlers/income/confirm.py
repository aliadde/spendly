from datetime import date

from persiantools.jdatetime import JalaliDate
from telethon import events

from spendly.services.income_service import get_income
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


def confirm_income_register(client):
    # Income confirmation handler
    @client.on(events.CallbackQuery(
        pattern=rb"^income:confirm$",
        func=lambda e: e.is_private
    ))
    async def confirm_income_handler(event):

        user_id = event.sender_id
        income = await get_income(user_id)

        if not income or income["step"] != "confirm":
            await event.answer(
                "این عملیات دیگر معتبر نیست.",
                alert=True,
            )
            return

        # TODO: Save income to database

        await event.answer(
            "مرحله ذخیره‌سازی هنوز پیاده‌سازی نشده است.",
            alert=True,
        )
