# utils/rate_limiter.py
from functools import wraps
from fastapi import Request, HTTPException
from starlette.status import HTTP_429_TOO_MANY_REQUESTS
from time import time

# In-memory store for rate limiting (for demonstration purposes)
rate_limit_store = {}


def rate_limiter(max_requests: int, period: int):
    """
    Decorator to limit the number of requests to an endpoint.
    :param max_requests: Maximum number of requests allowed.
    :param period: Time period in seconds for the rate limit.
    :return: Decorator function.
    """

    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            request: Request = kwargs.get("request")
            if request:
                client_ip = request.client.host
                current_time = time()
                if client_ip not in rate_limit_store:
                    rate_limit_store[client_ip] = []
                request_times = rate_limit_store[client_ip]

                # Remove outdated request times
                rate_limit_store[client_ip] = [
                    req_time
                    for req_time in request_times
                    if current_time - req_time < period
                ]

                if len(rate_limit_store[client_ip]) >= max_requests:
                    raise HTTPException(
                        status_code=HTTP_429_TOO_MANY_REQUESTS,
                        detail="Too many requests, please try again later.",
                    )

                rate_limit_store[client_ip].append(current_time)
            return await func(*args, **kwargs)

        return wrapper

    return decorator
