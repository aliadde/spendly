from datetime import datetime
from zoneinfo import ZoneInfo

from persiantools.jdatetime import JalaliDate
from telethon import events

from ..services.expense_service import (
    start_expense,
    get_expense,
    update_expense
)

from ..utils.validators import parse_amount
from ..keyboards.calendar import build_calendar


TEHRAN = ZoneInfo("Asia/Tehran")


def register(client):

    # Receive expense amount
    @client.on(events.NewMessage(
        incoming=True,
        func=lambda e: e.is_private
    ))
    async def expense_handler(event):

        user_id = event.sender_id
        text = event.raw_text

        expense = get_expense(user_id)

        if not expense:
            return

        if expense["step"] == "amount":

            amount = parse_amount(text)

            if amount is None:
                await event.respond(
                    "❌ مبلغ وارد شده معتبر نیست.\n\n"
                    "لطفاً مبلغ را به تومان وارد کنید.\n"
                    "مثال: ۲۵۰٬۰۰۰"
                )
                return

            update_expense(user_id, "amount", amount)
            update_expense(user_id, "step", "date")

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

    # Start expense registration
    @client.on(events.NewMessage(
        incoming=True,
        pattern=r"^ثبت هزینه$",
        func=lambda e: e.is_private
    ))
    async def start_expense_handler(event):

        user_id = event.sender_id

        start_expense(user_id)

        await event.respond(
            "💰 ثبت هزینه جدید\n\n"
            "لطفاً مبلغ هزینه را به تومان وارد کن.\n\n"
            "مثال: ۲۵۰٬۰۰۰"
        )

    # Handle calendar buttons
    @client.on(events.CallbackQuery(
        pattern=rb"^cal:",
        func=lambda e: e.is_private
    ))
    async def calendar_handler(event):

        user_id = event.sender_id
        expense = get_expense(user_id)

        if not expense or expense["step"] != "date":
            await event.answer("این تقویم دیگر فعال نیست.", alert=True)
            return

        data = event.data.decode().split(":")

        now = datetime.now(TEHRAN)
        today = JalaliDate(now.date())

        action = data[1]

        if action == "noop":
            await event.answer()
            return

        if action in ("prev", "next"):
            year = int(data[2])
            month = int(data[3])

            # Do not navigate beyond the current month
            if (year, month) > (today.year, today.month):
                await event.answer("امکان مشاهده تاریخ آینده وجود ندارد.")
                return

            await event.edit(
                "📅 تاریخ هزینه را انتخاب کن:",
                buttons=build_calendar(year, month, today)
            )
            await event.answer()
            return

        if action == "day":
            year = int(data[2])
            month = int(data[3])
            day = int(data[4])

            selected_date = JalaliDate(year, month, day)

            if selected_date > today:
                await event.answer("تاریخ آینده قابل انتخاب نیست.")
                return

            gregorian_date = selected_date.to_gregorian()

            update_expense(
                user_id,
                "date",
                gregorian_date.isoformat()
            )

            update_expense(user_id, "step", "time")

            await event.edit(
                "✅ تاریخ انتخاب شد.\n\n"
                f"📅 تاریخ: {selected_date.strftime('%Y/%m/%d', locale='fa')}\n\n"
                "حالا باید ساعت هزینه را انتخاب کنیم."
            )

            await event.answer()