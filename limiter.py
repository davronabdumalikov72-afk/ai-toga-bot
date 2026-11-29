"""Oddiy sirpanuvchi oyna (sliding window) asosidagi so'rovlar limiti."""
import time
from collections import defaultdict, deque


class RateLimiter:
    def __init__(self, max_calls: int = 10, period: float = 60.0):
        self.max_calls = max_calls
        self.period = period
        self._calls: dict[int, deque] = defaultdict(deque)

    def allow(self, user_id: int, now: float | None = None) -> bool:
        now = time.monotonic() if now is None else now
        calls = self._calls[user_id]
        while calls and now - calls[0] >= self.period:
            calls.popleft()
        if len(calls) >= self.max_calls:
            return False
        calls.append(now)
        return True

    def retry_after(self, user_id: int, now: float | None = None) -> float:
        """Necha soniyadan keyin yana so'rov yuborish mumkinligi."""
        now = time.monotonic() if now is None else now
        calls = self._calls[user_id]
        if len(calls) < self.max_calls:
            return 0.0
        return max(0.0, self.period - (now - calls[0]))
