from datetime import datetime
from zoneinfo import ZoneInfo

from persiantools.jdatetime import JalaliDate
from telethon import events

from ..services.expense_service import (
    cancel_expense,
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
from ..keyboards.expence import description_keyboard, confirm_expense_keyboard
from ..keyboards import main_keyboard

TEHRAN = ZoneInfo("Asia/Tehran")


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

def register(client):
    
    # Start expense registration
    @client.on(events.NewMessage(
        incoming=True,
        pattern=r"^ثبت هزینه$",
        func=lambda e: e.is_private
    ))
    async def start_expense_handler(event):

        user_id = event.sender_id

        await start_expense(user_id)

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

        expense = await get_expense(user_id)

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


    # Handle calendar buttons
    @client.on(events.CallbackQuery(
        pattern=rb"^cal:",
        func=lambda e: e.is_private
    ))
    async def calendar_handler(event):

        user_id = event.sender_id
        expense = await get_expense(user_id)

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

            await update_expense(
                user_id,
                "date",
                gregorian_date.isoformat()
            )

            await update_expense(user_id, "step", "time")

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

    # transaction confirmation handler
    @client.on(events.CallbackQuery(
        pattern=rb"^expense:confirm$",
        func=lambda e: e.is_private,
    ))
    async def confirm_expense_handler(event):

        user_id = event.sender_id
        expense = await get_expense(user_id)

        if not expense or expense["step"] != "confirm":
            await event.answer(
                "این عملیات دیگر معتبر نیست.",
                alert=True,
            )
            return

        # TODO: Save expense to database
        pass

        await event.answer(
            "مرحله ذخیره‌سازی هنوز پیاده‌سازی نشده است.",
            alert=True,
        )

        
    # expense:cancel
    @client.on(events.CallbackQuery(
        pattern="^expense:cancel$"
    ))
    async def expence_canceler(event):
        # user id ?
        user_id = event.sender_id
        expense = await cancel_expense(user_id)
        # now remove the user transactiooon for expese list
        del expense
        # now show user main menu again . (back to main)
        await event.respond(
            "❌ تراکنش با موفقیت لغو شد \n\n",
            buttons=main_keyboard()
        )
    