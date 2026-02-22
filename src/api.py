import os

from fastapi import FastAPI

from src.config.settings import get_logger, setup_logging
from src.routes import auth, posts, users
from src.utils import rate_limiter
from src.middleware.rate_limiter import RateLimiterMiddleware


def create_app() -> FastAPI:
    """
    Creates and configures the FastAPI application.

    Initialize Databases and Kafka instance.

    Sets up middleware, exception handlers, and includes API routers.

    Returns:
        FastAPI: The configured FastAPI application.
    """
    app = FastAPI()

    # Middleware
    app.add_middleware(
        middleware_class=RateLimiterMiddleware,
        max_requests=5,
        period=10,
    )

    # Routes
    app.include_router(router=users.router, tags=["users"])
    app.include_router(router=posts.router, tags=["posts"])
    app.include_router(router=auth.router, tags=["authentication"])

    return app


setup_logging()

app = create_app()

logger = get_logger(__name__)
logger.info("API is starting up")


@app.on_event("startup")
async def startup() -> None:
    """
    Initializes the database and Kafka brokers.
    """
    if os.getenv("TESTING") != "1":
        from src.utils.database.db import init_db
        from src.utils.kafka import init_kafka

        await init_db()
        init_kafka()
        logger.info("Database initialization and Kafka setup complete.")


@app.get("/")
@rate_limiter(max_requests=5, period=10)
async def root() -> dict:
    """
    Root endpoint for the API.
    """
    return {"message": "Twitter-Login App"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="localhost", port=8000, reload=True)
