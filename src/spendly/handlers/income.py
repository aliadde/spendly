from telethon import events

# income handler
async def income(event):
    print(event.text)
    await event.respond("باشه بریم درآمد هاتو ثبت کنیم")

def register(client):
    client.add_event_handler(
        income,
        events.NewMessage(pattern="ثبت درامد", incoming=True) 
    )
