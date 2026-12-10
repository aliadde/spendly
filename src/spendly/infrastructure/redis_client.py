from redis.asyncio import Redis

redis: Redis | None = None


async def connect_redis():
    global redis

    redis = Redis.from_url(
        "redis://localhost:6379",
        decode_responses=True,
    )

    return await redis.ping()


async def close_redis():
    global redis

    if redis is not None:
        await redis.aclose()
        redis = None
        
