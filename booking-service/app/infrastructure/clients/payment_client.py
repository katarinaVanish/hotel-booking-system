from decimal import Decimal
from uuid import UUID

import requests

from app.config.settings import settings


class PaymentServiceClient:
    def __init__(self):
        self.base_url = settings.PAYMENT_SERVICE_URL.rstrip("/")
        self.timeout = settings.SERVICE_TIMEOUT

    def process_payment(
        self,
        booking_id: UUID,
        user_id: UUID,
        amount: Decimal,
        currency: str,
    ) -> UUID:
        response = requests.post(
            f"{self.base_url}/payments",
            json={
                "booking_id": str(booking_id),
                "user_id": str(user_id),
                "amount": str(amount),
                "currency": currency,
            },
            timeout=self.timeout,
        )

        if not response.ok:
            raise RuntimeError(
                f"Payment Service returned {response.status_code}: "
                f"{response.text}"
            )

        data = response.json()

        payment_id = data.get("payment_id")

        if not payment_id:
            raise RuntimeError(
                "Payment Service response does not contain payment_id"
            )

        return UUID(payment_id)

    def refund_payment(self, payment_id: UUID) -> UUID:
        response = requests.post(
            f"{self.base_url}/payments/{payment_id}/refund",
            timeout=self.timeout,
        )

        if not response.ok:
            raise RuntimeError(
                f"Payment refund failed with "
                f"{response.status_code}: {response.text}"
            )

        data = response.json()

        refund_id = data.get("refund_id")

        if not refund_id:
            raise RuntimeError(
                "Payment Service response does not contain refund_id"
            )

        return UUID(refund_id)