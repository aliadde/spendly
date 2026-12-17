import logging
from datetime import date, time

from telethon import events

from spendly.handlers.income.description import build_confirmed_income_message
from spendly.services.income_service import get_income
from spendly.services.database_service import save_transaction
from spendly.menus import main_keyboard

def confirm_income_register(client):

    # Income confirmation handler
    @client.on(events.CallbackQuery(
        pattern=rb"^income:confirm$",
        func=lambda e: e.is_private,
    ))
    async def confirm_income_handler(event):

        telegram_id = event.sender_id
        income = await get_income(telegram_id)

        if not income or income["step"] != "confirm":
            await event.edit(
                "این عملیات دیگر معتبر نیست.",
                alert=True,
            )
            return

        try:
            sender = await event.get_sender()

            # Convert session values to Python date/time objects
            transaction_date = date.fromisoformat(income["date"])
            transaction_time = time.fromisoformat(income["time"])

            await save_transaction(
                telegram_id=telegram_id,
                username=sender.username,
                type_name="income",
                category_id=income["category_id"],
                amount=int(income["amount"]),
                transaction_date=transaction_date,
                transaction_time=transaction_time,
                description=income.get("description"),
            )

        except Exception:
            logging.exception("Failed to save income")

            await event.answer(
                "خطا در ذخیره درآمد. اطلاعات شما حفظ شده است؛ دوباره تلاش کنید.",
                alert=True,
            )
            return

        await event.edit(
            await build_confirmed_income_message(income, event)
        )
        await event.respond(
            "✅درآمد با موفقیت ثبت شد.",
            buttons=main_keyboard()
        )
