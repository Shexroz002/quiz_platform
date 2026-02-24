import time

TOKEN_BUCKET_LUA = """
    local key = KEYS[1]
    
    local capacity = tonumber(ARGV[1])
    local refill_rate = tonumber(ARGV[2])
    local now = tonumber(ARGV[3])
    
    local data = redis.call("HMGET", key, "tokens", "last_refill")
    
    local tokens = tonumber(data[1])
    local last_refill = tonumber(data[2])
    
    if tokens == nil then
        tokens = capacity
        last_refill = now
    end
    
    local elapsed = math.max(0, now - last_refill)
    local refill = elapsed * refill_rate
    tokens = math.min(capacity, tokens + refill)
    
    if tokens < 1 then
        redis.call("HMSET", key, "tokens", tokens, "last_refill", now)
        redis.call("EXPIRE", key, 3600)
        return 0
    end
    
    tokens = tokens - 1
    redis.call("HMSET", key, "tokens", tokens, "last_refill", now)
    redis.call("EXPIRE", key, 3600)
    
    return 1

"""


class AsyncTokenBucketRateLimiter:
    def __init__(self, redis_client, capacity, refill_rate):
        self.redis = redis_client
        self.capacity = capacity
        self.refill_rate = refill_rate
        self.script = self.redis.register_script(TOKEN_BUCKET_LUA)

    async def allow_request(self, key: str) -> bool:
        now = int(time.time())

        result = await self.script(
            keys=[key],
            args=[self.capacity, self.refill_rate, now]
        )

        return result == 1

