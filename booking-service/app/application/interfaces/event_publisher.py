from abc import ABC, abstractmethod

from app.domain.events.booking_events import DomainEvent


class EventPublisher(ABC):

    @abstractmethod
    def publish(self, event: DomainEvent) -> None:
        pass