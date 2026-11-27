import logging

from app.application.interfaces.event_publisher import EventPublisher
from app.domain.events.booking_events import DomainEvent


logger = logging.getLogger(__name__)


class LoggingEventPublisher(EventPublisher):

    def publish(self, event: DomainEvent) -> None:
        logger.info(
            "Domain event published: %s",
            event,
            extra={
                "event_id": str(event.event_id),
                "event_type": type(event).__name__,
            },
        )