from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.entities.payment import Payment


class PaymentRepository(ABC):

    @abstractmethod
    def add(self, payment: Payment) -> None:
        pass

    @abstractmethod
    def get_by_id(self, payment_id: UUID) -> Payment | None:
        pass

    @abstractmethod
    def get_by_booking_id(self, booking_id: UUID) -> Payment | None:
        pass

    @abstractmethod
    def update(self, payment: Payment) -> None:
        pass