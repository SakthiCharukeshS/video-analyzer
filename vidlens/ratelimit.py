"""Tiny in-memory per-visitor rate limiter (resets when the server restarts)."""
import threading
import time
from collections import defaultdict, deque


class RateLimiter:
    def __init__(self, limit: int, window_s: int = 3600):
        self.limit, self.window = limit, window_s
        self._hits: dict[str, deque] = defaultdict(deque)
        self._lock = threading.Lock()

    def _trim(self, q: deque, now: float) -> None:
        while q and now - q[0] >= self.window:
            q.popleft()

    def allow(self, key: str, now: float | None = None) -> bool:
        now = time.time() if now is None else now
        with self._lock:
            q = self._hits[key]
            self._trim(q, now)
            if len(q) >= self.limit:
                return False
            q.append(now)
            return True

    def retry_after(self, key: str, now: float | None = None) -> int:
        now = time.time() if now is None else now
        with self._lock:
            q = self._hits[key]
            self._trim(q, now)
            return int(self.window - (now - q[0])) + 1 if len(q) >= self.limit and q else 0

    def refund(self, key: str) -> None:
        """Give back the most recent slot (used when a second limiter rejects the request)."""
        with self._lock:
            q = self._hits.get(key)
            if q:
                q.pop()
