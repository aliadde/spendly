from datetime import datetime
from zoneinfo import ZoneInfo

from persiantools.jdatetime import JalaliDate
from telethon import events

from spendly.keyboards.calendar import build_calendar
from spendly.keyboards.time import build_hour_keyboard
from spendly.services.income_service import get_income, update_income


def calender_income_register(client):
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
