from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient

from src.config.settings import get_logger, settings
from src.models import gather_models

logger = get_logger(__name__)


async def init_db() -> None:
    """
    Initializes the database connection and Beanie client.
    """
    client = AsyncIOMotorClient(
        f"mongodb://{settings.MONGO_INITDB_ROOT_USERNAME}:"
        f"{settings.MONGO_INITDB_ROOT_PASSWORD}"
        f"@{settings.MONGODB_HOST}:{settings.MONGODB_PORT}"
    )
    logger.info("Initializing Beanie client with MongoDB")
    await init_beanie(client.my_db, document_models=gather_models())
    logger.info("Initialization of Beanie client with MongoDB is complete.")
