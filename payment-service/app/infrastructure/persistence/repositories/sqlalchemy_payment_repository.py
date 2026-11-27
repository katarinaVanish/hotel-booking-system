from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.entities.payment import Payment
from app.domain.repositories.payment_repository import PaymentRepository
from app.infrastructure.persistence.payment_model import PaymentModel


class SQLAlchemyPaymentRepository(PaymentRepository):

    def __init__(self, session: Session):
        self.session = session

    def add(self, payment: Payment) -> None:
        model = PaymentModel(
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
        )

        self.session.add(model)
        self.session.flush()

    def get_by_id(self, payment_id: UUID) -> Payment | None:
        model = self.session.scalar(
            select(PaymentModel).where(
                PaymentModel.payment_id == payment_id
            )
        )

        return self._to_domain(model) if model else None

    def get_by_booking_id(self, booking_id: UUID) -> Payment | None:
        model = self.session.scalar(
            select(PaymentModel).where(
                PaymentModel.booking_id == booking_id
            )
        )

        return self._to_domain(model) if model else None

    def update(self, payment: Payment) -> None:
        model = self.session.get(
            PaymentModel,
            payment.payment_id,
        )

        if model is None:
            raise ValueError("Payment record does not exist")

        model.status = payment.status
        model.provider_transaction_id = payment.provider_transaction_id
        model.failure_reason = payment.failure_reason
        model.refund_id = payment.refund_id
        model.refunded_at = payment.refunded_at
        model.updated_at = payment.updated_at

        self.session.flush()

    @staticmethod
    def _to_domain(model: PaymentModel) -> Payment:
        return Payment(
            payment_id=model.payment_id,
            booking_id=model.booking_id,
            user_id=model.user_id,
            amount=model.amount,
            currency=model.currency,
            status=model.status,
            provider_transaction_id=model.provider_transaction_id,
            failure_reason=model.failure_reason,
            refund_id=model.refund_id,
            refunded_at=model.refunded_at,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )