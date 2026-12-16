from datetime import datetime
from zoneinfo import ZoneInfo

from persiantools.jdatetime import JalaliDate
from telethon import events

from spendly.keyboards.calendar import build_calendar
from spendly.services.expense_service import get_expense, update_expense
from spendly.utils.validators import parse_amount

TEHRAN = ZoneInfo("Asia/Tehran")


def amount_expense_register(client):
    # Receive expense amount
    @client.on(events.NewMessage(
        incoming=True,
        pattern=r".*[۰-۹0-9].*",
        func=lambda e: e.is_private
    ))
    async def amount_expense_handler(event):

        user_id = event.sender_id
        text = event.raw_text

        expense = await get_expense(user_id)

        if not expense:
            return

        if expense["step"] == "amount":

            amount = parse_amount(text)

            if amount is None:
                await event.respond(
                    "❌ مبلغ وارد شده معتبر نیست.\n\n"
                    "لطفاً مبلغ را به تومان وارد کنید.\n"
                    "مثال:\n"
                    "۲۵۰٬۰۰۰\n"
                    "۲۵۰۰۰۰\n"
                    "250,000\n"
                    "250000\n"
                )
                return

            await update_expense(user_id, "amount", amount)
            await update_expense(user_id, "step", "date")

            now = datetime.now(TEHRAN)
            today = JalaliDate(now.date())

            await event.respond(
                "💰 مبلغ ثبت شد.\n"
                f"مبلغ: {amount:,} تومان\n\n"
                "📅 حالا تاریخ هزینه را انتخاب کن:",
                buttons=build_calendar(
                    today.year,
                    today.month,
                    today
                )
            )


