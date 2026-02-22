import os
import time
import logging
from confluent_kafka import Consumer, KafkaException
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

KAFKA_HOST = os.getenv("KAFKA_HOST", "kafka")
KAFKA_PORT = os.getenv("KAFKA_PORT", "9092")

# Configure logging
log_dir = "/logs"
os.makedirs(log_dir, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.FileHandler(f"{log_dir}/consumer.log"), logging.StreamHandler()],
)
logger = logging.getLogger(__name__)

config = {
    "bootstrap.servers": f"{KAFKA_HOST}:{KAFKA_PORT}",
    "group.id": "nosy_people",
    "auto.offset.reset": "earliest",
}


def assignment_callback(consumer, partitions) -> None:
    """
    Callback function for assigning partitions to the consumer.
    :param consumer:
    :param partitions:
    :return: None
    """
    for p in partitions:
        logger.info(f"Assigned to {p.topic}, partition {p.partition}")


def create_consumer() -> Consumer:
    """
    Create a Kafka consumer instance.
    """
    return Consumer(config)


def connect_consumer_with_retry(max_retries=5, delay=5):
    """
    Connect to Kafka with retries.
    :param max_retries:
    :param delay:
    :return: None
    """
    retries = 0
    while retries < max_retries:
        try:
            consumer = create_consumer()
            consumer.subscribe(
                ["twitter_login_requests"], on_assign=assignment_callback
            )
            return consumer
        except KafkaException as e:
            logger.error(f"Failed to connect to Kafka: {e}")
            retries += 1
            logger.info(f"Retrying in {delay} seconds... ({retries}/{max_retries})")
            time.sleep(delay)
    raise Exception("Unable to connect to Kafka after multiple retries.")


if __name__ == "__main__":
    consumer = None
    time.sleep(10)
    try:
        consumer = connect_consumer_with_retry()
    except Exception as e:
        logger.error(e)
        exit(1)

    topic = "twitter_login_requests"

    try:
        while True:
            msg = consumer.poll(1.0)
            if msg is None:
                logger.info("Waiting for messages...")
            elif msg.error():
                logger.error(f"ERROR: {msg.error()}")
            else:
                key = msg.key().decode("utf-8") if msg.key() else "No Key"
                value = msg.value().decode("utf-8")
                logger.info(
                    f"Consumed event from topic {msg.topic()}: key = {key} value = {value}"
                )
    except KeyboardInterrupt:
        pass
    finally:
        if consumer:
            consumer.close()
