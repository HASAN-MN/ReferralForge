from functools import lru_cache
import hashlib
@lru_cache(maxsize=256)
def cache_embedding_key(text: str) -> str: return hashlib.sha256(text.encode()).hexdigest()[:16]