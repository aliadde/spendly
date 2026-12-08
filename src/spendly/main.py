
from spendly.config import TOKEN
from spendly.client import client
from spendly.handlers import register_handlers


async def main():

    register_handlers(client)

    await client.start(bot_token=TOKEN)

    print("Spendly bot is running!")

    await client.run_until_disconnected()


with client:
    client.loop.run_until_complete(main())
