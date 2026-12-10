from telethon import events

from spendly.keyboards import main_keyboard
from spendly.services.income_service import cancel_income, get_income


def cancel_income_register(client):
    # Income cancellation handler
    @client.on(events.CallbackQuery(
        pattern=rb"^income:cancel$",
        func=lambda e: e.is_private
    ))
    async def cancel_income_handler(event):

        user_id = event.sender_id
        income = await get_income(user_id)

        if not income:
            await event.answer(
                "تراکنشی برای لغو وجود ندارد.",
                alert=True,
            )
            return

        await cancel_income(user_id)

        await event.edit(
            "❌ ثبت درآمد لغو شد."
        )

        await event.respond(
            "به منوی اصلی برگشتیم.",
            buttons=main_keyboard(),
        )

        await event.answer()
