from uuid import UUID, uuid4
from decimal import Decimal

from app.application.interfaces.payment_provider import PaymentProvider

from app.application.dto.payment_dto import (
    ProviderPaymentResultDTO,
    RefundResultDTO,
)


class MockPaymentProvider(PaymentProvider):
    def charge(
        self,
        payment_id: UUID,
        amount: Decimal,
        currency: str,
    ) -> ProviderPaymentResultDTO:

        transaction_id = f"mock-tx-{uuid4()}"

        print(
            f"[MOCK PAYMENT] Payment {payment_id}: "
            f"{amount} {currency} successfully processed"
        )

        return ProviderPaymentResultDTO(
            transaction_id=transaction_id
        )

    def refund(
        self,
        transaction_id: str,
    ) -> RefundResultDTO:

        refund_id = uuid4()

        print(
            f"[MOCK REFUND] Transaction {transaction_id}: "
            f"refund {refund_id} successfully processed"
        )

        return RefundResultDTO(
            refund_id=refund_id
        )