from telethon import events
from spendly.services.expense_service import start_expense

def start_expense_register(client):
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

