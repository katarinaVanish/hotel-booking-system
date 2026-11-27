
from decimal import Decimal
from uuid import UUID

import grpc

from app.config.settings import settings

from app.application.dto.integration_dto import (
    PaymentResultDTO,
    RefundResultDTO,
)

from app.infrastructure.grpc import (
    payment_pb2,
    payment_pb2_grpc,
)


class PaymentServiceClient:

    def __init__(self):
        address = (
            f"{settings.PAYMENT_GRPC_HOST}:"
            f"{settings.PAYMENT_GRPC_PORT}"
        )

        self.channel = grpc.insecure_channel(address)

        self.stub = payment_pb2_grpc.PaymentServiceStub(
            self.channel
        )

        self.timeout = settings.SERVICE_TIMEOUT

    def charge(
        self,
        booking_id: UUID,
        user_id: UUID,
        amount: Decimal,
        currency: str,
    ) -> PaymentResultDTO:

        request = payment_pb2.ProcessPaymentRequest(
            booking_id=str(booking_id),
            user_id=str(user_id),
            amount=str(amount),
            currency=currency,
        )

        try:
            response = self.stub.ProcessPayment(
                request,
                timeout=self.timeout,
            )

            return PaymentResultDTO(
                payment_id=UUID(response.payment_id)
            )

        except grpc.RpcError as exc:
            raise RuntimeError(
                f"Payment gRPC error: {exc.code().name}: "
                f"{exc.details()}"
            ) from exc

    def process_payment(
        self,
        booking_id: UUID,
        user_id: UUID,
        amount: Decimal,
        currency: str,
    ) -> UUID:

        result = self.charge(
            booking_id=booking_id,
            user_id=user_id,
            amount=amount,
            currency=currency,
        )

        return result.payment_id

    def refund(
        self,
        payment_id: UUID,
    ) -> RefundResultDTO:

        request = payment_pb2.RefundPaymentRequest(
            payment_id=str(payment_id)
        )

        try:
            response = self.stub.RefundPayment(
                request,
                timeout=self.timeout,
            )

            return RefundResultDTO(
                refund_id=UUID(response.refund_id)
            )

        except grpc.RpcError as exc:
            raise RuntimeError(
                f"Payment refund gRPC error: {exc.code().name}: "
                f"{exc.details()}"
            ) from exc

    def refund_payment(
        self,
        payment_id: UUID,
    ) -> UUID:

        result = self.refund(payment_id)

        return result.refund_id

    def close(self):
        self.channel.close()
