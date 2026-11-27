from app.domain.exceptions.payment_exceptions import PaymentNotFoundError

from app.application.dto.payment_dto import PaymentDTO


class GetPayment:
    def __init__(self, repository):
        self.repository = repository

    def execute(self, payment_id):
        payment = self.repository.get_by_id(payment_id)

        if payment is None:
            raise PaymentNotFoundError(
                f"Payment {payment_id} was not found"
            )

        return PaymentDTO(
            payment_id=payment.payment_id,
            booking_id=payment.booking_id,
            user_id=payment.user_id,
            amount=payment.amount,
            currency=payment.currency,
            status=payment.status,
            provider_transaction_id=payment.provider_transaction_id,
            failure_reason=payment.failure_reason,
            refund_id=payment.refund_id,
            refunded_at=payment.refunded_at,
            created_at=payment.created_at,
            updated_at=payment.updated_at,
        )