import httpx
from uuid import UUID
from datetime import date, datetime

from app.config.settings import settings

from app.application.interfaces.availability_gateway import (
    AvailabilityGateway,
)

from app.application.dto.integration_dto import (
    AvailabilityReservationDTO,
)


class AvailabilityServiceClient(AvailabilityGateway):

    def __init__(self):
        self.base_url = settings.AVAILABILITY_SERVICE_URL.rstrip("/")
        self.timeout = settings.SERVICE_TIMEOUT

    def reserve_room(
        self,
        room_id: UUID,
        start_date: date,
        end_date: date,
    ) -> AvailabilityReservationDTO:

        response = self._request(
            "POST",
            "/reservations",
            json={
                "room_id": str(room_id),
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
            },
        )

        data = response.json()

        return AvailabilityReservationDTO(
            reservation_id=UUID(data["reservation_id"]),
            expires_at=datetime.fromisoformat(
                data["expires_at"].replace("Z", "+00:00")
            ),
        )

    def confirm_reservation(
        self,
        reservation_id: UUID,
    ) -> None:

        self._request(
            "POST",
            f"/reservations/{reservation_id}/confirm",
        )

    def release_reservation(
        self,
        reservation_id: UUID,
    ) -> None:

        self._request(
            "POST",
            f"/reservations/{reservation_id}/release",
        )

    def _request(self, method: str, path: str, **kwargs):

        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.request(
                    method,
                    f"{self.base_url}{path}",
                    **kwargs,
                )

                response.raise_for_status()
                return response

        except httpx.HTTPStatusError as error:
            raise RuntimeError(
                f"Availability Service returned HTTP "
                f"{error.response.status_code}: "
                f"{error.response.text}"
            ) from error

        except httpx.RequestError as error:
            raise RuntimeError(
                f"Availability Service is unavailable: {error}"
            ) from error