from app.core.config import redis_client, REDIS_TTL
from redis.exceptions import RedisError
from fastapi import HTTPException, status

import json


async def spam_check(ip: str, username: str):
    key = f"login:{ip}:{username}"
    try:
        attempts = await redis_client.incr(key)
        if attempts == 1:
            await redis_client.expire(key, REDIS_TTL)
        if attempts > 3:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many attempts",
            )
    except RedisError:
        pass  # Log as "Rate limit service unavailable"


async def clear_login_attempts(ip: str, username: str):
    try:
        key = f"login:{ip}:{username}"
        await redis_client.delete(key)
    except RedisError:
        pass  # Log as "Clear cache service unavailable"


async def cache_data(fetcher, key: str):
    try:
        cached = await redis_client.get(key)
        if cached:
            return json.loads(cached)
    except RedisError:
        return await fetcher()

    data = await fetcher()

    try:
        await redis_client.set(key, json.dumps(data), ex=REDIS_TTL)
    except RedisError:
        pass  # Log as "Cache service unavailable"
    return data
