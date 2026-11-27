import json
import logging

import pika

from app.config.settings import settings


logger = logging.getLogger(__name__)


class RabbitMQPublisher:
    """
    Отправляет события из Transaction Outbox в RabbitMQ.
    """

    def __init__(self):
        self.url = settings.RABBITMQ_URL
        self.exchange = settings.RABBITMQ_EXCHANGE

    def publish(
        self,
        event_type: str,
        payload: dict,
    ) -> None:

        parameters = pika.URLParameters(self.url)

        connection = pika.BlockingConnection(parameters)

        try:
            channel = connection.channel()

            channel.exchange_declare(
                exchange=self.exchange,
                exchange_type="topic",
                durable=True,
            )

            channel.basic_publish(
                exchange=self.exchange,
                routing_key=event_type,
                body=json.dumps(
                    payload,
                    default=str,
                ),
                properties=pika.BasicProperties(
                    delivery_mode=2,
                    content_type="application/json",
                    type=event_type,
                ),
            )

            logger.info(
                "Event published to RabbitMQ: %s",
                event_type,
            )

        finally:
            connection.close()