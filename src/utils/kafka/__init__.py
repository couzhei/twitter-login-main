from quixstreams import Application
from src.config.settings import get_logger
from src.config.settings import settings

logger = get_logger(__name__)

KAFKA_BROKER_ADDRESS = f"{settings.KAFKA_HOST}:{settings.KAFKA_PORT}"

kafka_app = Application(
    broker_address=KAFKA_BROKER_ADDRESS,
    loglevel="DEBUG",
)


def init_kafka() -> None:
    global kafka_app
    try:
        logger.info("Initializing Kafka...")
        kafka_app = Application(
            broker_address=KAFKA_BROKER_ADDRESS,
            loglevel="DEBUG",
        )
    except Exception as e:
        logger.error(e)
        logger.error("Initializing Kafka failed!")
    logger.info("Kafka initialization complete! Here's the instance %s", kafka_app)
