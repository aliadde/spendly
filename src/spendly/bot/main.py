import os
import dotenv
from telethon import TelegramClient, events

# environment loading
dotenv.load_dotenv()
TOKEN = os.getenv("TOKEN")
API_ID = os.getenv("API_ID")
API_HASH = os.getenv("API_HASH")

# session creation
client = TelegramClient(
    "spendly_session",
    API_ID,
    API_HASH
)


@client.on(events.NewMessage)
async def message_handler(event: events.NewMessage.Event):
    await event.respond(event.text)

@client.on(events.NewMessage(pattern="/start"))
async def start_handler(event):
    await event.respond(
        "Welcome to Spendly!\n"
        "Your personal expense tracker."
    )

async def main():
    await client.start(bot_token=TOKEN)

    print("Spendly bot is running!")

    await client.run_until_disconnected()


with client:
    client.loop.run_until_complete(main())
