from uuid import UUID

from fastapi import APIRouter, Depends, status

from app.application.dto.payment_dto import ProcessPaymentDTO

from app.application.use_cases.process_payment import ProcessPayment
from app.application.use_cases.refund_payment import RefundPayment
from app.application.use_cases.get_payment import GetPayment

from app.presentation.api.schemas import (
    ProcessPaymentRequest,
    PaymentResponse,
    RefundResponse,
)

from app.presentation.api.dependencies import (
    get_process_payment,
    get_refund_payment,
    get_get_payment,
)


router = APIRouter(
    prefix="/payments",
    tags=["Payments"],
)


@router.post(
    "",
    response_model=PaymentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Process payment",
)
def process_payment(
    request: ProcessPaymentRequest,
    use_case: ProcessPayment = Depends(get_process_payment),
):
    dto = ProcessPaymentDTO(
        booking_id=request.booking_id,
        user_id=request.user_id,
        amount=request.amount,
        currency=request.currency,
    )

    result = use_case.execute(dto)

    return PaymentResponse.model_validate(result)


@router.get(
    "/{payment_id}",
    response_model=PaymentResponse,
    summary="Get payment by ID",
)
def get_payment(
    payment_id: UUID,
    use_case: GetPayment = Depends(get_get_payment),
):
    result = use_case.execute(payment_id)

    return PaymentResponse.model_validate(result)


@router.post(
    "/{payment_id}/refund",
    response_model=RefundResponse,
    summary="Refund payment",
)
def refund_payment(
    payment_id: UUID,
    use_case: RefundPayment = Depends(get_refund_payment),
):
    result = use_case.execute(payment_id)

    return RefundResponse(
        payment_id=payment_id,
        refund_id=result.refund_id,
        status="REFUNDED",
    )