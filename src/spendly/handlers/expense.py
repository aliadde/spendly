from datetime import datetime
from zoneinfo import ZoneInfo

from persiantools.jdatetime import JalaliDate
from telethon import events

from ..services.expense_service import (
    start_expense,
    get_expense,
    update_expense
)
from ..keyboards.time import (
    build_hour_keyboard,
    build_minute_keyboard
)
from datetime import date
from ..utils.amount_formatter import format_amount
from ..utils.validators import parse_amount
from ..keyboards.calendar import build_calendar


TEHRAN = ZoneInfo("Asia/Tehran")


def register(client):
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

    # Receive expense amount
    @client.on(events.NewMessage(
        incoming=True,
        pattern=r".*[۰-۹0-9].*",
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
                "🕒 حالا ساعت هزینه را انتخاب کن:",
                buttons=build_hour_keyboard()
            )

            await event.answer()

    # Handle time selection
    @client.on(events.CallbackQuery(
        pattern=rb"^time:",
        func=lambda e: e.is_private
    ))
    async def time_handler(event):

        user_id = event.sender_id
        expense = get_expense(user_id)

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

            update_expense(user_id, "hour", hour)
            update_expense(user_id, "step", "minute")

            await event.edit(
                f"🕒 ساعت انتخاب‌شده: {hour:02d}\n\n"
                "حالا دقیقه را انتخاب کن:",
                buttons=build_minute_keyboard(hour)
            )

            await event.answer()
            return

        # Return to hour selection
        if action == "back":

            update_expense(user_id, "step", "time")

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

            update_expense(user_id, "time", selected_time)
            update_expense(user_id, "step", "description")

            
            transaction_date = date.fromisoformat(expense.get("date"))

            jalali_date = JalaliDate.to_jalali(
                transaction_date.year,
                transaction_date.month,
                transaction_date.day
            )

            formatted_date = jalali_date.strftime("%Y/%m/%d")
            
            await event.edit(
                "✅  با موفقیت انتخاب شد.\n\n"
                f"💲 هزینه: {format_amount(expense.get("amount"))} تومان \n\n"
                f"🕒 ساعت تراکنش: {selected_time}\n\n"
                f"🕒 تاریخ تراکنش: {formatted_date}\n\n"
                "مرحله بعدی: توضیحات هزینه (بابت)."
            )

            await event.answer()
            return
