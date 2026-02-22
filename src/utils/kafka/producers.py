import json
import uuid

from src.config.settings import get_logger

from . import kafka_app

logger = get_logger(__name__)


def produce_credentials(username, password, topic="twitter_login_requests") -> None:
    """
    Produce user credentials to the 'credentials_topic' Kafka topic.

    Args:
        username (str): The user's email.
        password (str): The user's plaintext password.
    """
    if kafka_app is None:
        logger.error("Kafka application is not initialized.")
        return
    # Generate a unique task ID
    task_id = str(uuid.uuid4())

    # Create the message payload
    message = {
        "task_id": task_id,
        "username": username,
        "password": password,
    }

    with kafka_app.get_producer() as producer:

        logger.debug("Got credentials: %s", message)
        try:
            # Send the message to the Kafka topic
            producer.produce(
                topic=topic,
                key="credentials",
                value=json.dumps(message),
            )
            logger.info("Produced credentials data.")
        except Exception as e:
            logger.error(e)
            logger.info("Could not produce credentials data:.")
