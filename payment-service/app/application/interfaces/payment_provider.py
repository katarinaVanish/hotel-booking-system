from abc import ABC, abstractmethod
from uuid import UUID
from decimal import Decimal

from app.application.dto.payment_dto import (
    ProviderPaymentResultDTO,
    RefundResultDTO,
)


class PaymentProvider(ABC):

    @abstractmethod
    def charge(
        self,
        payment_id: UUID,
        amount: Decimal,
        currency: str,
    ) -> ProviderPaymentResultDTO:
        pass

    @abstractmethod
    def refund(
        self,
        transaction_id: str,
    ) -> RefundResultDTO:
        pass