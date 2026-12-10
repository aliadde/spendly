from telethon import events
from spendly.services.expense_service import get_expense
from spendly.utils.amount_formatter import format_amount
from persiantools.jdatetime import JalaliDate
from datetime import date


def confirm_expense_register(client):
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

        