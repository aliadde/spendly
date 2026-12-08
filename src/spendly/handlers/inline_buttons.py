from telethon import events


async def callback_handler(event):

    data = event.data.decode("utf-8")

    if data == "expense":
        await event.respond("You selected Expense.")

    elif data == "income":
        await event.respond("You selected Income.")
        
    
def register(client):
    client.add_event_handler(
        callback_handler,
        events.callbackquery
    )
