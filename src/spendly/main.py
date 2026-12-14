
from spendly.config import TOKEN
from spendly.client import client
from spendly.handlers import register_handlers
from spendly.infrastructure.redis_client import connect_redis, close_redis
from spendly.database.initialization import initialize_database


async def main():

    await connect_redis()
    try :
        
        register_handlers(client)

        # initial database sqlite
        await initialize_database()
        
        await client.start(bot_token=TOKEN)

        print("Spendly bot is running!")

        await client.run_until_disconnected()

    finally:
        await client.disconnect()
        await close_redis()


with client:
    client.loop.run_until_complete(main())
