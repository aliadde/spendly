import json

from spendly.infrastructure import redis_client


SESSION_TTL = 600


def _get_redis():
    if redis_client.redis is None:
        raise RuntimeError("Redis is not connected.")

    return redis_client.redis


def _make_key(namespace: str, user_id: int) -> str:
    return f"spendly:{namespace}:{user_id}"


async def get_session(namespace: str, user_id: int) -> dict | None:
    redis = _get_redis()

    key = _make_key(namespace, user_id)

    data = await redis.get(key)

    if data is None:
        return None

    return json.loads(data)


async def set_session(
    namespace: str,
    user_id: int,
    data: dict,
) -> None:
    redis = _get_redis()

    key = _make_key(namespace, user_id)

    await redis.set(
        key,
        json.dumps(data, ensure_ascii=False),
        ex=SESSION_TTL,
    )


async def delete_session(namespace: str, user_id: int) -> None:
    redis = _get_redis()

    key = _make_key(namespace, user_id)

    await redis.delete(key)
    

async def pop_session(namespace: str, user_id: int) -> dict | None:
    redis = _get_redis()

    key = _make_key(namespace, user_id)

    data = await redis.getdel(key)

    if data is None:
        return None

    return json.loads(data)

async def update_session(
    namespace: str,
    user_id: int,
    key: str,
    value,
) -> None:
    redis = _get_redis()

    session = await get_session(namespace, user_id)

    if session is None:
        return

    session[key] = value

    await set_session(namespace, user_id, session)