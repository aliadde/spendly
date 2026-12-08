from telethon import events, Button


# Expense handler
async def Expense(event):
    print(event.text)
    buttons = (
        (Button.inline(text="امروز", data="today")),
        (Button.inline(text="ثبت تاریخ", data="date"))
    )
    await event.respond("باشه بریم هزینه هاتو ثبت کنیم",buttons=buttons)

    
def register(client):
    client.add_event_handler(
        Expense,
        events.NewMessage(pattern="ثبت هزینه", incoming=True)
    )
