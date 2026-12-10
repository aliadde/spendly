from datetime import datetime
from zoneinfo import ZoneInfo

from persiantools.jdatetime import JalaliDate
from telethon import events

from spendly.keyboards.calendar import build_calendar
from spendly.keyboards.time import build_hour_keyboard
from spendly.services.expense_service import get_expense, update_expense

TEHRAN = ZoneInfo("Asia/Tehran")


def calender_expense_register(client):
    # Handle calendar buttons
    @client.on(events.CallbackQuery(
        pattern=rb"^cal:",
        func=lambda e: e.is_private
    ))
    async def expense_calendar_handler(event):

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

