import time
from threading import Lock
class TokenBucket:
    def __init__(self, capacity: int, refill_per_second: float):
        self.capacity, self.tokens, self.refill, self.last, self.lock = capacity, float(capacity), refill_per_second, time.monotonic(), Lock()
    def consume(self, n: int = 1) -> bool:
        with self.lock:
            now = time.monotonic()
            self.tokens = min(self.capacity, self.tokens + (now - self.last) * self.refill)
            self.last = now
            if self.tokens >= n:
                self.tokens -= n
                return True
            return False
email_bucket = TokenBucket(capacity=30, refill_per_second=30 / (8 * 3600))