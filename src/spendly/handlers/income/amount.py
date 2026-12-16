
from datetime import datetime
from zoneinfo import ZoneInfo

from persiantools.jdatetime import JalaliDate
from telethon import  events

from spendly.keyboards.calendar import build_calendar
from spendly.services.income_service import get_income, update_income
from spendly.utils.validators import parse_amount


def amount_income_register(client):
    # Receive income amount
    @client.on(events.NewMessage(
        incoming=True,
        pattern=r".*[۰-۹0-9].*",
        func=lambda e: e.is_private
    ))
    async def income_handler(event):

        user_id = event.sender_id
        text = event.raw_text

        income = await get_income(user_id)

        if not income:
            return

        if income["step"] == "amount":

            amount = parse_amount(text)

            if amount is None:
                await event.edit(
                    "❌ مبلغ وارد شده معتبر نیست.\n\n"
                    "لطفاً مبلغ را به تومان وارد کنید.\n"
                    "وارد کردن مقدار به صورت های زیر تماما امکان پذیر است.\n"
                    "مثال:\n"
                    "۲۵۰٬۰۰۰\n"
                    "۲۵۰۰۰۰\n"
                    "250,000\n"
                    "250000\n"
                )
                return

            await update_income(user_id, "amount", amount)
            await update_income(user_id, "step", "date")

            now = datetime.now(ZoneInfo("Asia/Tehran"))
            today = JalaliDate(now.date())

            await event.respond(
                "💰 مبلغ درآمد ثبت شد.\n"
                f"مبلغ: {amount:,} تومان\n\n"
                "📅 حالا تاریخ درآمد را انتخاب کن:",
                buttons=build_calendar(
                    today.year,
                    today.month,
                    today,
                    prefix="income_cal"
                )
            )
