from telethon import events
from spendly.services.income_service import start_income
from spendly.services.expense_service import cancel_expense
from spendly.services.income_service import cancel_income


def start_income_register(client):
    # Start income registration
    @client.on(events.NewMessage(
        incoming=True,
        pattern=r"^ثبت درآمد$",
        func=lambda e: e.is_private
    ))
    async def start_income_handler(event):

        user_id = event.sender_id

        # clean all expense or income session 
        await cancel_income(user_id)
        await cancel_expense(user_id)
        

        await start_income(user_id)

        await event.respond(
            "💰 ثبت درآمد جدید\n\n"
            "لطفاً مبلغ درآمد را به تومان وارد کن.\n\n"
            "وارد کردن مقدار به صورت های زیر تماما امکان پذیر است.\n"
            "مثال:\n"
            "۲۵۰٬۰۰۰\n"
            "۲۵۰۰۰۰\n"
            "250,000\n"
            "250000\n"
        )
