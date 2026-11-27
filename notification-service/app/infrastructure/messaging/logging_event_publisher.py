import logging

from app.domain.events.notification_events import DomainEvent
from app.application.interfaces.event_publisher import EventPublisher


logger = logging.getLogger("notification-service.events")


class LoggingEventPublisher(EventPublisher):

    def publish(self, event: DomainEvent) -> None:
        logger.info(
            "Domain event published",
            extra={
                "event_id": str(event.event_id),
                "event_type": type(event).__name__,
            },
        )