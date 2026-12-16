import logging
from datetime import date, time

from telethon import events

from spendly.handlers.expense.description import build_confirmed_expense_message
from spendly.keyboards import main_keyboard
from spendly.services.expense_service import get_expense
from spendly.services.database_service import save_transaction


def confirm_expense_register(client):

    @client.on(events.CallbackQuery(
        pattern=rb"^expense:confirm$",
        func=lambda e: e.is_private,
    ))
    async def confirm_expense_handler(event):

        telegram_id = event.sender_id
        expense = await get_expense(telegram_id)

        if not expense or expense["step"] != "confirm":
            await event.answer(
                "این عملیات دیگر معتبر نیست.",
                alert=True,
            )
            return

        try:
            sender = await event.get_sender()

            # Convert session values to Python date/time objects
            transaction_date = date.fromisoformat(expense["date"])
            transaction_time = time.fromisoformat(expense["time"])

            await save_transaction(
                telegram_id=telegram_id,
                username=sender.username,
                type_name="expense",
                category_id=expense.get("category_id"),
                amount=int(expense["amount"]),
                transaction_date=transaction_date,
                transaction_time=transaction_time,
                description=expense.get("description"),
            )

        except Exception:
            logging.exception("Failed to save expense")

            await event.answer(
                "خطا در ذخیره هزینه. اطلاعات شما حفظ شده است؛ دوباره تلاش کنید.",
                alert=True,
            )
            return

        await event.edit(
            await build_confirmed_expense_message(expense, event)
        )
        await event.respond(
            "✅درآمد با موفقیت ثبت شد.",
            buttons=main_keyboard()
        )