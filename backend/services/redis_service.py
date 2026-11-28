import hashlib

from redis.asyncio import Redis
from redis.exceptions import RedisError

from backend.config import REDIS_URL


LOGIN_RATE_LIMIT = 30
LOGIN_RATE_WINDOW_SECONDS = 60

redis_client: Redis | None = None


class RedisUnavailableError(RuntimeError):
    pass


async def connect_redis() -> bool:
    global redis_client

    if not REDIS_URL:
        return False

    candidate = Redis.from_url(
        REDIS_URL,
        decode_responses=True,
        socket_connect_timeout=2,
        socket_timeout=2,
    )

    try:
        await candidate.ping()
    except RedisError:
        await candidate.aclose()
        raise

    redis_client = candidate
    return True


async def close_redis() -> None:
    global redis_client

    if redis_client is not None:
        await redis_client.aclose()
        redis_client = None


async def login_rate_limit_retry_after(client_ip: str) -> int | None:
    if not REDIS_URL:
        return None

    if redis_client is None:
        raise RedisUnavailableError("Redis has not been initialized.")

    ip_digest = hashlib.sha256(
        client_ip.encode("utf-8")
    ).hexdigest()

    script = """
    local count = redis.call('INCR', KEYS[1])
    if count == 1 then
        redis.call('EXPIRE', KEYS[1], ARGV[1])
    end
    return {count, redis.call('TTL', KEYS[1])}
    """

    try:
        count, ttl = await redis_client.eval(
            script,
            1,
            f"auth:login:{ip_digest}",
            LOGIN_RATE_WINDOW_SECONDS,
        )
    except RedisError as error:
        raise RedisUnavailableError(
            "Redis login rate limiting is unavailable."
        ) from error

    if count <= LOGIN_RATE_LIMIT:
        return None

    return max(int(ttl), 1)


async def get_redis_status() -> str:
    if not REDIS_URL:
        return "disabled"

    if redis_client is None:
        return "disconnected"

    await redis_client.ping()
    return "connected"
