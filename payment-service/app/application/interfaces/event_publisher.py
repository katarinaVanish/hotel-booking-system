from abc import ABC, abstractmethod

from app.domain.events.payment_events import DomainEvent


class EventPublisher(ABC):

    @abstractmethod
    def publish(self, event: DomainEvent) -> None:
        pass