from app.domain.entities.payment import Payment
from app.domain.exceptions.payment_exceptions import (
    PaymentAlreadyExistsError,
    PaymentProviderError,
)
from app.domain.events.payment_events import (
    PaymentSucceeded,
    PaymentFailed,
    create_event,
)

from app.application.dto.payment_dto import (
    ProcessPaymentDTO,
    PaymentDTO,
)

from app.domain.value_objects.payment_status import PaymentStatus


class ProcessPayment:
    def __init__(
        self,
        repository,
        payment_provider,
        event_publisher,
    ):
        self.repository = repository
        self.payment_provider = payment_provider
        self.event_publisher = event_publisher

    def execute(self, dto: ProcessPaymentDTO) -> PaymentDTO:
        existing = self.repository.get_by_booking_id(dto.booking_id)

        if existing is not None:
            if existing.status == PaymentStatus.SUCCEEDED:
                return self._to_dto(existing)

            raise PaymentAlreadyExistsError(
                "A payment already exists for this booking"
            )

        payment = Payment(
            booking_id=dto.booking_id,
            user_id=dto.user_id,
            amount=dto.amount,
            currency=dto.currency,
        )

        self.repository.add(payment)

        try:
            result = self.payment_provider.charge(
                payment_id=payment.payment_id,
                amount=payment.amount,
                currency=payment.currency,
            )

            payment.mark_as_succeeded(result.transaction_id)
            self.repository.update(payment)

            event = create_event(
                PaymentSucceeded,
                payment_id=payment.payment_id,
                booking_id=payment.booking_id,
                user_id=payment.user_id,
                amount=str(payment.amount),
                currency=payment.currency,
            )

            self.event_publisher.publish(event)

        except Exception as exc:
            if payment.status == PaymentStatus.PENDING:
                payment.mark_as_failed(str(exc))
                self.repository.update(payment)

                self.event_publisher.publish(
                    create_event(
                        PaymentFailed,
                        payment_id=payment.payment_id,
                        booking_id=payment.booking_id,
                        reason=str(exc),
                    )
                )

            raise PaymentProviderError(
                f"Payment processing failed: {exc}"
            ) from exc

        return self._to_dto(payment)

    @staticmethod
    def _to_dto(payment: Payment) -> PaymentDTO:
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