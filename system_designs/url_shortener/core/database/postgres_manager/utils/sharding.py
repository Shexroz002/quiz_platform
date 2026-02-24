# core/sharding.py

import hashlib
import bisect
from core.settings import DATABASE_SHARDS


class ConsistentHashRing:
    def __init__(self, shards: list[str]):
        self.ring = {}
        self.sorted_keys = []

        for shard in shards:
            key = self._hash(shard)
            self.ring[key] = shard
            self.sorted_keys.append(key)

        self.sorted_keys.sort()

    def _hash(self, value: str) -> int:
        return int(hashlib.md5(value.encode()).hexdigest(), 16)

    def get_shard(self, key: str) -> str:
        hash_key = self._hash(key)
        idx = bisect.bisect(self.sorted_keys, hash_key) % len(self.sorted_keys)
        return self.ring[self.sorted_keys[idx]]


SHARD_RING = ConsistentHashRing(
    shards=list(DATABASE_SHARDS.keys())
)


