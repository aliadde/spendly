from telethon import events, Button


# /start handler
async def start_handler(event):

    # buttons definition
    buttons = [
        [Button.text("ثبت هزینه"), Button.text("ثبت درامد")]
    ]

    await event.respond(
        "Welcome to Spendly!\n"
        "Choose an option:",
        buttons=buttons
    )


def register(client):
    client.add_event_handler(
        start_handler,
        events.NewMessage(pattern="/start", incoming=True)
    )
