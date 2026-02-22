import redis
from fastapi import HTTPException, Request

from src.config.settings import get_logger, settings

logger = get_logger(__name__)

# Redis client for token blacklist and rate limiting
redis_client = redis.Redis(
    host=settings.REDIS_HOST, port=settings.REDIS_PORT, db=0, decode_responses=True
)


class TokenBlacklist:
    @staticmethod
    async def add_to_blacklist(token: str, expires_in: int) -> None:
        """Add a token to the blacklist with expiration"""
        try:
            redis_client.setex(f"blacklist:{token}", expires_in, "1")
        except Exception as e:
            logger.error(f"Failed to blacklist token: {e}")
            raise HTTPException(status_code=500, detail="Internal server error")

    @staticmethod
    async def is_blacklisted(token: str) -> bool:
        """Check if a token is blacklisted"""
        try:
            return bool(redis_client.exists(f"blacklist:{token}"))
        except Exception as e:
            logger.error(f"Failed to check blacklisted token: {e}")
            return True


class RateLimiter:
    def __init__(self, requests_per_minute: int = 60):
        self.requests_per_minute = requests_per_minute

    async def check_rate_limit(self, request: Request) -> None:
        """Check if the request exceeds rate limit"""
        client_ip = request.client.host
        key = f"rate_limit:{client_ip}"

        try:
            requests = redis_client.get(key)
            if requests is None:
                redis_client.setex(key, 60, "1")
            else:
                requests = int(requests)
                if requests >= self.requests_per_minute:
                    raise HTTPException(
                        status_code=429,
                        detail="Too many requests. Please try again later.",
                    )
                redis_client.incr(key)
        except redis.RedisError as e:
            logger.error(f"Rate limiting error: {e}")
            # Fail open to avoid blocking legitimate traffic
            return None
