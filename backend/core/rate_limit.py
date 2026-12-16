import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request, status


class RateLimiter:
    def __init__(self, max_requests: int, window_seconds: int) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._requests: defaultdict[str, deque[float]] = defaultdict(deque)

    def _client_key(self, request: Request) -> str:
        if request.client is None or not request.client.host:
            return "unknown"
        return request.client.host

    def __call__(self, request: Request) -> None:
        key = self._client_key(request)
        now = time.monotonic()
        cutoff = now - self.window_seconds
        timestamps = self._requests[key]

        while timestamps and timestamps[0] <= cutoff:
            timestamps.popleft()

        if len(timestamps) >= self.max_requests:
            retry_after = max(1, int(self.window_seconds - (now - timestamps[0])) + 1)
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Забагато запитів. Спробуйте пізніше.",
                headers={"Retry-After": str(retry_after)},
            )

        timestamps.append(now)

    def reset(self) -> None:
        self._requests.clear()


login_rate_limiter = RateLimiter(max_requests=10, window_seconds=60)
feedback_rate_limiter = RateLimiter(max_requests=5, window_seconds=60)


def reset_rate_limiters() -> None:
    login_rate_limiter.reset()
    feedback_rate_limiter.reset()
