from telethon import events
from datetime import datetime, date
from zoneinfo import ZoneInfo

from persiantools.jdatetime import JalaliDate

from spendly.keyboards.expence import (
    description_keyboard,
    confirm_income_keyboard,
)

from ..keyboards.calendar import build_calendar
from ..keyboards.time import build_hour_keyboard, build_minute_keyboard
from ..keyboards import main_keyboard

from ..services.income_service import (
    start_income,
    get_income,
    update_income,
    cancel_income,
)

from ..utils.validators import parse_amount
from ..utils.amount_formatter import format_amount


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


def register(client):

    # Start income registration
    @client.on(events.NewMessage(
        incoming=True,
        pattern=r"^ثبت درآمد$",
        func=lambda e: e.is_private
    ))
    async def start_income_handler(event):

        user_id = event.sender_id

        await start_income(user_id)

        await event.respond(
            "💰 ثبت درآمد جدید\n\n"
            "لطفاً مبلغ درآمد را به تومان وارد کن.\n\n"
            "مثال: ۲۵۰٬۰۰۰"
        )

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
                await event.respond(
                    "❌ مبلغ وارد شده معتبر نیست.\n\n"
                    "لطفاً مبلغ را به تومان وارد کنید.\n"
                    "مثال: ۲۵۰٬۰۰۰"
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

    # Handle income calendar buttons
    @client.on(events.CallbackQuery(
        pattern=rb"^income_cal:",
        func=lambda e: e.is_private
    ))
    async def income_calendar_handler(event):

        user_id = event.sender_id
        income = await get_income(user_id)

        if not income or income["step"] != "date":
            await event.answer(
                "این تقویم دیگر فعال نیست.",
                alert=True
            )
            return

        data = event.data.decode().split(":")

        now = datetime.now(ZoneInfo("Asia/Tehran"))
        today = JalaliDate(now.date())

        action = data[1]

        if action == "noop":
            await event.answer()
            return

        if action in ("prev", "next"):

            year = int(data[2])
            month = int(data[3])

            if (year, month) > (today.year, today.month):
                await event.answer(
                    "امکان مشاهده تاریخ آینده وجود ندارد."
                )
                return

            await event.edit(
                "📅 تاریخ درآمد را انتخاب کن:",
                buttons=build_calendar(
                    year,
                    month,
                    today,
                    prefix="income_cal"
                )
            )

            await event.answer()
            return

        if action == "day":

            year = int(data[2])
            month = int(data[3])
            day = int(data[4])

            selected_date = JalaliDate(year, month, day)

            if selected_date > today:
                await event.answer(
                    "تاریخ آینده قابل انتخاب نیست."
                )
                return

            gregorian_date = selected_date.to_gregorian()

            await update_income(
                user_id,
                "date",
                gregorian_date.isoformat()
            )

            await update_income(user_id, "step", "time")

            await event.edit(
                "✅ تاریخ انتخاب شد.\n\n"
                f"📅 تاریخ: {selected_date.strftime('%Y/%m/%d', locale='fa')}\n\n"
                "🕒 حالا ساعت درآمد را انتخاب کن:",
                buttons=build_hour_keyboard(prefix="income_time")
            )

            await event.answer()
            return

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

    # Income cancellation handler
    @client.on(events.CallbackQuery(
        pattern=rb"^income:cancel$",
        func=lambda e: e.is_private
    ))
    async def cancel_income_handler(event):

        user_id = event.sender_id
        income = await get_income(user_id)

        if not income:
            await event.answer(
                "تراکنشی برای لغو وجود ندارد.",
                alert=True,
            )
            return

        await cancel_income(user_id)

        await event.edit(
            "❌ ثبت درآمد لغو شد."
        )

        await event.respond(
            "به منوی اصلی برگشتیم.",
            buttons=main_keyboard(),
        )

        await event.answer()
