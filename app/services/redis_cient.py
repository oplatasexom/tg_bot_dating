from redis import asyncio as aioredis
from config.settings import settings

redis_client = None

async def init_redis():
    global redis_client
    redis_client = await aioredis.from_url(
        settings.REDIS_URL,
        encoding="utf-8",
        decode_responses=True
    )
    await redis_client.ping()
    print("✅ Redis подключён")
    return redis_client

async def get_redis():
    return redis_client

async def close_redis():
    if redis_client:
        await redis_client.close()