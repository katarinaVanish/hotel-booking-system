import logging

from app.application.ports.event_publisher import EventPublisher
from app.domain.events.user_events import DomainEvent


logger = logging.getLogger(__name__)


class LoggingEventPublisher(EventPublisher):

    def publish(self, event: DomainEvent) -> None:
        logger.info(
            "Domain event: %s | %r",
            type(event).__name__,
            event
        )