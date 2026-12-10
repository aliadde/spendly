from telethon import events

from spendly.keyboards import main_keyboard
from spendly.services.expense_service import cancel_expense


def cancel_expense_register(client):
    # expense:cancel
    @client.on(events.CallbackQuery(
        pattern="^expense:cancel$"
    ))
    async def cancel_expence_handler(event):
        # user id ?
        user_id = event.sender_id
        expense = await cancel_expense(user_id)
        # now remove the user transactiooon for expese list
        del expense
        # now show user main menu again . (back to main)
        await event.respond(
            "❌ تراکنش با موفقیت لغو شد \n\n",
            buttons=main_keyboard()
        )