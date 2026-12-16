from datetime import date

from persiantools.jdatetime import JalaliDate
from telethon import events

from spendly.keyboards.expence import confirm_expense_keyboard
from spendly.services.expense_service import get_expense, update_expense
from spendly.utils.amount_formatter import format_amount


def build_confirmation_message(expense):

    transaction_date = date.fromisoformat(
        expense.get("date")
    )

    jalali_date = JalaliDate.to_jalali(
        transaction_date.year,
        transaction_date.month,
        transaction_date.day,
    )

    formatted_date = jalali_date.strftime("%Y/%m/%d")

    description = expense.get("description") or "بدون توضیحات"

    return (
        "🧾 **بررسی نهایی هزینه**\n\n"
        f"💰 مبلغ: {format_amount(expense.get('amount'))} تومان\n\n"
        f"📅 تاریخ: {formatted_date}\n\n"
        f"🕒 ساعت: {expense.get('time')}\n\n"
        f"📝 بابت: {description}\n\n"
        "آیا اطلاعات بالا صحیح است؟"
    )
    
def build_confirmed_expense_message(expense):

    transaction_date = date.fromisoformat(
        expense.get("date")
    )

    jalali_date = JalaliDate.to_jalali(
        transaction_date.year,
        transaction_date.month,
        transaction_date.day,
    )

    formatted_date = jalali_date.strftime("%Y/%m/%d")

    description = expense.get("description") or "بدون توضیحات"

    return (
        "✅ **ثبت شد**\n\n"
        f"💰 مبلغ: {format_amount(expense.get('amount'))} تومان\n\n"
        f"📅 تاریخ: {formatted_date}\n\n"
        f"🕒 ساعت: {expense.get('time')}\n\n"
        f"📝 بابت: {description}\n\n"
    )
    
def description_expense_register(client):
    
    # description handler for getting description
    @client.on(events.NewMessage(incoming=True))
    async def description_handler(event):
        user_id = event.sender_id
        expense = await get_expense(user_id)

        if expense and expense["step"] == "description":
            description = event.raw_text.strip()

            if not description:
                await event.respond("لطفاً توضیحات معتبر وارد کن.")
                return


            await update_expense(user_id, "description", description)
            await update_expense(user_id, "step", "confirm")

            expense = await get_expense(user_id)

            await event.respond(
                build_confirmation_message(expense),
                buttons=confirm_expense_keyboard(),
            )

            return

    # description handler for بدون توضیحات
    @client.on(
        events.CallbackQuery(
            pattern=rb"^expense:skip_description$",
            func=lambda e: e.is_private,
        )
    )
    async def skip_description_handler(event):

        user_id = event.sender_id
        expense = await get_expense(user_id)

        if not expense or expense["step"] != "description":
            await event.answer("این عملیات دیگر معتبر نیست.", alert=True)
            return

        await update_expense(user_id, "description", None)
        await update_expense(user_id, "step", "confirm")

        await event.edit(
            "✅ بدون توضیحات ثبت شد.\n"
            "آماده ورود به مرحله تأیید نهایی هستیم."
        )

        # دریافت اطلاعات به‌روز هزینه
        expense = await get_expense(user_id)
    
        await event.respond(
            build_confirmation_message(expense),
            buttons=confirm_expense_keyboard(),
        )

