from app.domain.exceptions.payment_exceptions import PaymentNotFoundError
from app.domain.events.payment_events import (
    PaymentRefunded,
    create_event,
)

from app.application.dto.payment_dto import (
    PaymentDTO,
    RefundResultDTO,
)


class RefundPayment:
    def __init__(
        self,
        repository,
        payment_provider,
        event_publisher,
    ):
        self.repository = repository
        self.payment_provider = payment_provider
        self.event_publisher = event_publisher

    def execute(self, payment_id) -> RefundResultDTO:
        payment = self.repository.get_by_id(payment_id)

        if payment is None:
            raise PaymentNotFoundError(
                f"Payment {payment_id} was not found"
            )

        if payment.refund_id is not None:
            return RefundResultDTO(
                refund_id=payment.refund_id
            )

        result = self.payment_provider.refund(
            transaction_id=payment.provider_transaction_id
        )

        payment.refund(result.refund_id)
        self.repository.update(payment)

        self.event_publisher.publish(
            create_event(
                PaymentRefunded,
                payment_id=payment.payment_id,
                booking_id=payment.booking_id,
                refund_id=result.refund_id,
            )
        )

        return RefundResultDTO(
            refund_id=result.refund_id
        )