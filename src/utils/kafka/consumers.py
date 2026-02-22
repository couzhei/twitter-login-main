from confluent_kafka import Consumer, KafkaException

from config.settings import settings

config = {
    "bootstrap.servers": f"{settings.KAFKA_HOST}:{settings.KAFKA_PORT}",
    "group.id": "nosy_people",
    "auto.offset.reset": "earliest",
    # "enable.auto.commit": False,
}


def assignment_callback(consumer, partitions):
    """
    Callback function for assigning partitions to the consumer.
    """
    for p in partitions:
        print(f"Assigned to {p.topic}, partition {p.partition}")


if __name__ == "__main__":
    consumer = Consumer(config)

    # Subscribe to topic
    topic = "twitter_login_requests"
    consumer.subscribe([topic])

    # Poll for new messages from Kafka and print them.
    try:
        while True:
            msg = consumer.poll(1.0)
            if msg is None:
                # Initial message consumption may take up to
                # `session.timeout.ms` for the consumer group to
                # rebalance and start consuming
                print("Waiting...")
            elif msg.error():
                print("ERROR: %s".format(msg.error()))
            else:
                # Extract the (optional) key and value, and print.
                print(
                    "Consumed event from topic {topic}: key = {key:12} value = {value:12}".format(
                        topic=msg.topic(),
                        key=msg.key().decode("utf-8"),
                        value=msg.value().decode("utf-8"),
                    )
                )
    except KeyboardInterrupt:
        pass
    finally:
        # Leave group and commit final offsets
        consumer.close()
