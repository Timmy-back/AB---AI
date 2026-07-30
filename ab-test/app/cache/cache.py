import redis.asyncio as redis

redis_client = redis.Redis(

    host = "localhost",
    port= 6379,
    decode_responses = True

)

async def get_cached_assignment(*, device_token: str, experiment_key: str) -> str | None:
    key = f"{device_token}:{experiment_key}"
    return await redis_client.get(key)

async def set_cached_assignment(*, device_token: str, experiment_key: str, value: str):
    key = f"{device_token}:{experiment_key}"
    await redis_client.setex(key, 3600, str(value))

async def clear_device_assigment(*, device_token: str):
    pattern = f"{device_token}:*"
    keys = await redis_client.keys(pattern)
    if keys:
        await redis_client.delete(*keys)
