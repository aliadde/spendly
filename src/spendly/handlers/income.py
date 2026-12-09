from telethon import events

from ..services.income_service import (
    start_income,
    get_income,
    update_income,
)

from ..utils.validators import parse_amount


def register(client):

    # Start income registration
    @client.on(events.NewMessage(
        incoming=True,
        pattern=r"^ثبت درآمد$",
        func=lambda e: e.is_private
    ))
    async def start_income_handler(event):

        user_id = event.sender_id

        start_income(user_id)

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

        income = get_income(user_id)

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

            update_income(user_id, "amount", amount)
            update_income(user_id, "step", "date")

            await event.respond(
                "💰 مبلغ درآمد ثبت شد.\n"
                f"مبلغ: {amount:,} تومان\n\n"
                "مرحله دریافت مبلغ با موفقیت انجام شد."
            )
