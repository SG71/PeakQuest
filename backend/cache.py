import json
import hashlib
from flask import request
from extension import redis_client

def get_set_cache(cache_key, loader):
    cached_value = redis_client.get(cache_key)
    if cached_value:
        return json.loads(cached_value)
    value = loader()
    redis_client.set(cache_key, json.dumps(value), ex=300)
    return value

def cache_key(endpoint):
    query_hash = hashlib.sha256(request.query_string).hexdigest()
    return f"treks:{endpoint}:{query_hash}"

def invalidate_cache():
    redis_client.flushdb()