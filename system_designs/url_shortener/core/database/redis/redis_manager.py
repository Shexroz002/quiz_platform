import redis.asyncio as redis
from core import settings


class RedisManager:
    def __init__(self) -> None:
        self._client: redis.Redis | None = None

    async def connect(self) -> None:
        if self._client:
            return

        self._client = redis.from_url(
            settings.REDIS_URL,
            decode_responses=True,
            max_connections=settings.REDIS_MAX_CONNECTIONS,
            socket_timeout=settings.REDIS_SOCKET_TIMEOUT,
            socket_connect_timeout=settings.REDIS_SOCKET_CONNECT_TIMEOUT,
            health_check_interval=30,
        )

        await self._client.ping()

    async def disconnect(self) -> None:
        if self._client:
            await self._client.close()
            self._client = None

    def get_client(self) -> redis.Redis:
        if not self._client:
            raise RuntimeError("Redis is not initialized")
        return self._client


redis_manager = RedisManager()


def get_redis():
    return  redis_manager.get_client()
