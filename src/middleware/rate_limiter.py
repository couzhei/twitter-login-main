# src/middleware/rate_limiter.py
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from starlette.exceptions import HTTPException
from starlette.status import HTTP_429_TOO_MANY_REQUESTS
from time import time

# In-memory store for rate limiting (for demonstration purposes)
rate_limit_store = {}


class RateLimiterMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, max_requests: int, period: int):
        super().__init__(app)
        self.max_requests = max_requests
        self.period = period

    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host
        current_time = time()
        if client_ip not in rate_limit_store:
            rate_limit_store[client_ip] = []
        request_times = rate_limit_store[client_ip]

        # Remove outdated request times
        rate_limit_store[client_ip] = [
            req_time
            for req_time in request_times
            if current_time - req_time < self.period
        ]

        if len(rate_limit_store[client_ip]) >= self.max_requests:
            return Response(
                content="Too many requests, please try again later.",
                status_code=HTTP_429_TOO_MANY_REQUESTS,
            )

        rate_limit_store[client_ip].append(current_time)
        response = await call_next(request)
        return response
