from telethon import events

from ..services.expense_service import (
    start_expense,
    get_expense,
    update_expense,
    cancel_expense
)

from ..utils.validators import parse_amount


def register(client):

    # persian digit regector
    @client.on(events.NewMessage(pattern="^[۰-۹]*$",incoming=True))
    async def digit_regecter(event):
        await event.respond(
            """ لطفا از اعداد انگلیسی استفاده کنید و از موارد زیییر پرهیز کنید:
            - فاصله بین اعداد
            - فاصله در اول متن و در آخر متنن 
            - گذاشتن ویرگول بین اعداد
            
            حالا دوباره ارسال کنید"""
        )
    
    # Receive expense amount
    @client.on(events.NewMessage(pattern="^[0-9]*$",incoming=True))
    async def expense_handler(event):

        user_id = event.sender_id
        text = event.raw_text

        expense = get_expense(user_id)

        # Ignore users who are not registering an expense
        if not expense:
            return

        # Amount step
        if expense["step"] == "amount":

            amount = parse_amount(text)

            if amount is None:

                await event.respond(
                    "❌ مبلغ وارد شده معتبر نیست.\n\n"
                    "لطفاً مبلغ را به تومان وارد کنید.\n"
                    "مثال: ۲۵۰٬۰۰۰"
                )

                return

            update_expense(
                user_id,
                "amount",
                amount
            )

            update_expense(
                user_id,
                "step",
                "date"
            )

            await event.respond(
                "✅ مبلغ ثبت شد.\n\n"
                f"مبلغ: {amount:,} تومان\n\n"
                "حالا باید تاریخ تراکنش را انتخاب کنیم."
            )


    # Start expense registration
    @client.on(events.NewMessage(
        incoming=True,
        pattern=r"^ثبت هزینه$"
    ))
    async def start_expense_handler(event):

        user_id = event.sender_id

        start_expense(user_id)

        await event.respond(
            "💰 ثبت هزینه جدید\n\n"
            "لطفاً مبلغ هزینه را به تومان وارد کنید.\n\n"
            "مثال: ۲۵۰٬۰۰۰"
        )
