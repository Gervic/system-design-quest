"""Small in-memory sliding-window rate limiter for the authentication endpoints.

State lives in the process: it is reset by a restart and not shared between workers. That is enough for a
single-instance deployment; a shared store (database or Redis) is the upgrade path (see ADR 0003).
"""
import threading
import time
from collections import defaultdict, deque
from typing import Callable, Deque, Dict, Optional

from fastapi import Request

from app.core.config import settings


class SlidingWindowLimiter:
    def __init__(self, clock: Callable[[], float] = time.monotonic):
        self._clock = clock
        self._events: Dict[str, Deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def _prune(self, key: str, window: float) -> Deque[float]:
        events = self._events[key]
        cutoff = self._clock() - window
        while events and events[0] <= cutoff:
            events.popleft()
        if not events:
            self._events.pop(key, None)
        return events

    def count(self, key: str, window: float) -> int:
        with self._lock:
            return len(self._prune(key, window))

    def retry_after(self, key: str, window: float) -> int:
        """Seconds until the oldest event leaves the window (at least 1)."""
        with self._lock:
            events = self._prune(key, window)
            if not events:
                return 1
            return max(1, int(events[0] + window - self._clock()) + 1)

    def hit(self, key: str, window: float) -> None:
        with self._lock:
            self._prune(key, window)
            self._events[key].append(self._clock())

    def reset(self, key: Optional[str] = None) -> None:
        with self._lock:
            if key is None:
                self._events.clear()
            else:
                self._events.pop(key, None)


limiter = SlidingWindowLimiter()


def client_ip(request: Request) -> str:
    """The caller's address. Behind the Next.js server every request comes from that server, so its
    forwarded address is used only when AUTH_TRUST_PROXY_HEADERS is on (the API must not be reachable
    directly then, or the header could be spoofed)."""
    if settings.AUTH_TRUST_PROXY_HEADERS:
        forwarded = request.headers.get("x-forwarded-for", "").split(",")[0].strip()
        if forwarded:
            return forwarded[:64]
    return request.client.host if request.client else "unknown"
