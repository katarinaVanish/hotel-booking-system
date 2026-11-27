import uuid

from app.infrastructure.persistence.repositories.sqlalchemy_booking_repository import (
    SQLAlchemyBookingRepository,
)


def test_get_booking_by_id_api(client, db_session, booking):
    repository = SQLAlchemyBookingRepository(db_session)
    repository.add(booking)

    response = client.get(
        f"/bookings/{booking.booking_id.value}"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["booking_id"] == str(booking.booking_id.value)
    assert data["user_id"] == str(booking.user_id.value)
    assert data["room_id"] == str(booking.room_id.value)
    assert data["status"] == booking.status.name
    assert data["currency"] == booking.total_price.currency
    assert len(data["guests"]) == 1
    assert data["guests"][0]["full_name"] == "Test Guest"
    assert data["guests"][0]["email"] == "test@example.com"


def test_get_bookings_by_user_id_api(client, db_session, booking):
    repository = SQLAlchemyBookingRepository(db_session)
    repository.add(booking)

    response = client.get(
        f"/bookings/user/{booking.user_id.value}"
    )

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["booking_id"] == str(booking.booking_id.value)
    assert data[0]["user_id"] == str(booking.user_id.value)


def test_get_nonexistent_booking_api(client):
    nonexistent_id = uuid.uuid4()

    response = client.get(
        f"/bookings/{nonexistent_id}"
    )

    assert response.status_code == 404