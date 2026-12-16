from telethon import events
from spendly.services.expense_service import start_expense
from spendly.services.expense_service import cancel_expense
from spendly.services.income_service import cancel_income

def start_expense_register(client):
    # Start expense registration
    @client.on(events.NewMessage(
        incoming=True,
        pattern=r"^ثبت هزینه$",
        func=lambda e: e.is_private
    ))
    async def start_expense_handler(event):

        user_id = event.sender_id

        # clean all expense or income session 
        await cancel_income(user_id)
        await cancel_expense(user_id)
        
        await start_expense(user_id)

        await event.respond(
            "💰 ثبت هزینه جدید\n\n"
            "لطفاً مبلغ هزینه را به تومان وارد کن.\n\n"
            "وارد کردن مقدار به صورت های زیر تماما امکان پذیر است.\n"
            "مثال:\n"
            "۲۵۰٬۰۰۰\n"
            "۲۵۰۰۰۰\n"
            "250,000\n"
            "250000\n"
        )

