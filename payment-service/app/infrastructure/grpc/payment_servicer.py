
from decimal import Decimal
from uuid import UUID

import grpc
from google.protobuf.timestamp_pb2 import Timestamp

from app.application.dto.payment_dto import ProcessPaymentDTO
from app.application.use_cases.process_payment import ProcessPayment
from app.application.use_cases.get_payment import GetPayment
from app.application.use_cases.refund_payment import RefundPayment

from app.infrastructure.persistence.database import SessionLocal
from app.infrastructure.persistence.repositories.sqlalchemy_payment_repository import (
    SQLAlchemyPaymentRepository,
)

from app.presentation.api.dependencies import (
    get_payment_provider,
    get_event_publisher,
)

from app.infrastructure.grpc import (
    payment_pb2,
    payment_pb2_grpc,
)


def to_timestamp(value):
    if value is None:
        return None

    timestamp = Timestamp()
    timestamp.FromDatetime(value)
    return timestamp


def payment_to_proto(dto):
    response = payment_pb2.PaymentResponse(
        payment_id=str(dto.payment_id),
        booking_id=str(dto.booking_id),
        user_id=str(dto.user_id),
        amount=str(dto.amount),
        currency=dto.currency,
        status=dto.status.value,
        created_at=to_timestamp(dto.created_at),
        updated_at=to_timestamp(dto.updated_at),
    )

    if dto.provider_transaction_id is not None:
        response.provider_transaction_id = dto.provider_transaction_id

    if dto.failure_reason is not None:
        response.failure_reason = dto.failure_reason

    if dto.refund_id is not None:
        response.refund_id = str(dto.refund_id)

    if dto.refunded_at is not None:
        response.refunded_at.CopyFrom(to_timestamp(dto.refunded_at))

    return response


def abort_for_exception(context, exc):
    error_name = type(exc).__name__

    if isinstance(exc, ValueError):
        code = grpc.StatusCode.INVALID_ARGUMENT
    elif error_name == "PaymentNotFoundError":
        code = grpc.StatusCode.NOT_FOUND
    elif error_name == "PaymentAlreadyExistsError":
        code = grpc.StatusCode.ALREADY_EXISTS
    elif error_name == "InvalidPaymentStateError":
        code = grpc.StatusCode.FAILED_PRECONDITION
    elif error_name == "PaymentProviderError":
        code = grpc.StatusCode.UNAVAILABLE
    else:
        code = grpc.StatusCode.INTERNAL

    context.abort(code, str(exc))


class PaymentServicer(payment_pb2_grpc.PaymentServiceServicer):

    def ProcessPayment(self, request, context):
        try:
            dto = ProcessPaymentDTO(
                booking_id=UUID(request.booking_id),
                user_id=UUID(request.user_id),
                amount=Decimal(request.amount),
                currency=request.currency,
            )

            with SessionLocal() as db:
                try:
                    repository = SQLAlchemyPaymentRepository(db)

                    use_case = ProcessPayment(
                        repository=repository,
                        payment_provider=get_payment_provider(),
                        event_publisher=get_event_publisher(),
                    )

                    result = use_case.execute(dto)
                    response = payment_to_proto(result)

                    db.commit()
                    return response

                except Exception:
                    db.rollback()
                    raise

        except Exception as exc:
            abort_for_exception(context, exc)

    def GetPayment(self, request, context):
        try:
            payment_id = UUID(request.payment_id)

            with SessionLocal() as db:
                use_case = GetPayment(
                    repository=SQLAlchemyPaymentRepository(db)
                )

                result = use_case.execute(payment_id)
                return payment_to_proto(result)

        except Exception as exc:
            abort_for_exception(context, exc)

    def RefundPayment(self, request, context):
        try:
            payment_id = UUID(request.payment_id)

            with SessionLocal() as db:
                try:
                    use_case = RefundPayment(
                        repository=SQLAlchemyPaymentRepository(db),
                        payment_provider=get_payment_provider(),
                        event_publisher=get_event_publisher(),
                    )

                    result = use_case.execute(payment_id)

                    response = payment_pb2.RefundResponse(
                        payment_id=str(payment_id),
                        refund_id=str(result.refund_id),
                        status="REFUNDED",
                    )

                    db.commit()
                    return response

                except Exception:
                    db.rollback()
                    raise

        except Exception as exc:
            abort_for_exception(context, exc)
