import datetime
import logging
from typing import Any

from cachetools import TTLCache
import redis
import simplejson

from src.settings import settings

logger = logging.getLogger()

conn_cache = TTLCache(maxsize=1, ttl=60)
if settings.environment != "test":
    redis_pool = redis.ConnectionPool.from_url(settings.redis_url, max_connections=settings.redis_max_connections)
else:
    import fakeredis
    fake_server = fakeredis.FakeServer()
    redis_pool = redis.ConnectionPool(
        connection_class=fakeredis.FakeConnection,
        server=fake_server
        )


class BaseService:
    prefix: str = settings.redis_prefix
    ttl: int = settings.redis_default_ttl
    use_json: bool = True

    def _get_conn(self) -> redis.Redis:
        conn = conn_cache.get(self.__class__.__name__)
        if not conn:
            conn = redis.Redis(
                connection_pool=redis_pool, decode_responses=True, max_connections=settings.redis_max_connections
            )
            conn_cache[self.__class__.__name__] = conn
        return conn

    def get(self, key: str, default: Any = None) -> dict | int | float | bool | str | None:
        value = self._get_conn().get(f"{self.prefix}{key}")
        if value is None:
            return default
        if self.use_json:
            return simplejson.loads(value)
        else:
            return value

    def get_list(self, max_count: int | None) -> dict[str, dict[str, Any]]:
        all_data = {}
        conn = self._get_conn()
        i = 0
        for key in conn.scan_iter(f"{self.prefix}*"):
            clear_key = key.decode('utf-8').replace(self.prefix, "")
            all_data[clear_key] = simplejson.loads(conn.get(key))
            i += 1
            if i == max_count:
                break

        return all_data

    def set(self, key: str, value: Any, ex=None) -> str:
        def custom_serializer(obj):
            if isinstance(obj, (datetime.datetime, datetime.date)):
                return obj.isoformat()
            else:
                return str(obj)

        if self.use_json:
            value = simplejson.dumps(value, ensure_ascii=False, default=custom_serializer)
        if ex is None:
            ex = self.ttl
        self._get_conn().set(f"{self.prefix}{key}", value=value, ex=ex)
        return value

    def incr(self, key: str, ex=None):
        if ex is None:
            ex = self.ttl
        conn = self._get_conn()
        value = conn.incr(f"{self.prefix}{key}")
        conn.expire(f"{self.prefix}{key}", time=ex)
        return value

    def delete(self, key: str):
        self._get_conn().delete(f"{self.prefix}{key}")

    def delete_all(self):
        conn = self._get_conn()
        for key in conn.scan_iter(f"{self.prefix}*"):
            conn.delete(key)
