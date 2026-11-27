from abc import ABC, abstractmethod
from decimal import Decimal
from uuid import UUID

from app.application.dto.integration_dto import (
    PaymentResultDTO,
    RefundResultDTO,
)


class PaymentGateway(ABC):

    @abstractmethod
    def charge(
        self,
        booking_id: UUID,
        user_id: UUID,
        amount: Decimal,
        currency: str,
    ) -> PaymentResultDTO:
        pass

    @abstractmethod
    def refund(
        self,
        payment_id: UUID,
    ) -> RefundResultDTO:
        pass