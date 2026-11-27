import logging

from app.application.interfaces.event_publisher import EventPublisher
from app.domain.events.payment_events import DomainEvent

# пока локально, позже  RabbitMQ

logger = logging.getLogger("payment-service.events")


class LoggingEventPublisher(EventPublisher):

    def publish(self, event: DomainEvent) -> None:
        logger.info(
            "Domain event published",
            extra={
                "event_id": str(event.event_id),
                "event_type": type(event).__name__,
            },
        )