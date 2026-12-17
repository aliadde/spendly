from datetime import date

from persiantools.jdatetime import JalaliDate
from telethon import events
from spendly.keyboards.expence import confirm_income_keyboard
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

def build_confirmed_income_message(income):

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
        "✅ ** ثبت شد**\n\n"
        f"💰 مبلغ: {format_amount(income.get('amount'))} تومان\n\n"
        f"📅 تاریخ: {formatted_date}\n\n"
        f"🕒 ساعت: {income.get('time')}\n\n"
        f"📝 بابت: {description}\n\n"
    )

def description_income_register(client):
    # Receive income description
    @client.on(events.NewMessage(incoming=True))
    async def income_description_handler(event):

        if not event.is_private:
            return

        user_id = event.sender_id
        income = await get_income(user_id)

        if not income or income["step"] != "description":
            return

        description = event.raw_text.strip()

        if not description:
            await event.respond(
                "لطفاً توضیحات معتبر وارد کن."
            )
            return

        await update_income(user_id, "description", description)
        await update_income(user_id, "step", "confirm")

        income = await get_income(user_id)

        await event.respond(
            build_income_confirmation_message(income),
            buttons=confirm_income_keyboard(),
        )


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
