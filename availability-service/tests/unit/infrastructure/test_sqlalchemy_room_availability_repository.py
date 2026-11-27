from datetime import date, datetime, timedelta, timezone
from unittest.mock import Mock
from uuid import uuid4

from sqlalchemy.dialects.postgresql import Range

from app.domain.entities.room_availability import RoomAvailability
from app.domain.value_objects.room_id import RoomId
from app.domain.value_objects.reservation_id import ReservationId
from app.domain.value_objects.date_range import DateRange
from app.domain.value_objects.availability_status import (
    AvailabilityStatus,
)

from app.infrastructure.persistence.repositories.room_availability_repository import (
    SQLAlchemyRoomAvailabilityRepository,
)

from app.infrastructure.persistence.room_availability_model import (
    RoomAvailabilityModel,
)


def create_reservation(**kwargs):
    now = datetime.now(timezone.utc)

    data = {
        "room_id": RoomId(uuid4()),
        "date_range": DateRange(
            date(2026, 11, 22),
            date(2026, 11, 25),
        ),
        "expires_at": now + timedelta(minutes=15),
        "created_at": now,
        "updated_at": now,
    }

    data.update(kwargs)

    return RoomAvailability(**data)


def create_repository():
    session = Mock()

    repository = SQLAlchemyRoomAvailabilityRepository(session)

    return repository, session


# -------------------------
# _to_model
# -------------------------

def test_to_model_converts_domain_to_model():
    reservation = create_reservation()

    model = (
        SQLAlchemyRoomAvailabilityRepository._to_model(
            reservation
        )
    )

    assert isinstance(model, RoomAvailabilityModel)

    assert model.reservation_id == reservation.reservation_id.value
    assert model.room_id == reservation.room_id.value

    assert model.date_range.lower == reservation.date_range.start_date
    assert model.date_range.upper == reservation.date_range.end_date
    assert model.date_range.bounds == "[)"

    assert model.status == reservation.status
    assert model.expires_at == reservation.expires_at
    assert model.created_at == reservation.created_at
    assert model.updated_at == reservation.updated_at


# -------------------------
# _to_domain
# -------------------------

def test_to_domain_converts_model_to_domain():
    now = datetime.now(timezone.utc)

    reservation_id = uuid4()
    room_id = uuid4()

    model = Mock()

    model.reservation_id = reservation_id
    model.room_id = room_id
    model.date_range = Range(
        date(2026, 11, 22),
        date(2026, 11, 25),
        bounds="[)",
    )
    model.status = AvailabilityStatus.RESERVED
    model.expires_at = now + timedelta(minutes=15)
    model.created_at = now
    model.updated_at = now

    reservation = (
        SQLAlchemyRoomAvailabilityRepository._to_domain(
            model
        )
    )

    assert isinstance(reservation, RoomAvailability)

    assert reservation.reservation_id.value == reservation_id
    assert reservation.room_id.value == room_id

    assert reservation.date_range.start_date == date(2026, 11, 22)
    assert reservation.date_range.end_date == date(2026, 11, 25)

    assert reservation.status == AvailabilityStatus.RESERVED
    assert reservation.expires_at == model.expires_at


# -------------------------
# _update_model
# -------------------------

def test_update_model_updates_reservation_fields():
    reservation = create_reservation(
        status=AvailabilityStatus.CONFIRMED
    )

    model = Mock()

    SQLAlchemyRoomAvailabilityRepository._update_model(
        model,
        reservation,
    )

    assert model.status == AvailabilityStatus.CONFIRMED
    assert model.expires_at == reservation.expires_at
    assert model.updated_at == reservation.updated_at


# -------------------------
# add
# -------------------------

def test_add_reservation():
    repository, session = create_repository()

    reservation = create_reservation()

    repository.add(reservation)

    session.add.assert_called_once()

    model = session.add.call_args.args[0]

    assert isinstance(model, RoomAvailabilityModel)
    assert model.reservation_id == reservation.reservation_id.value

    session.flush.assert_called_once()


# -------------------------
# get_by_reservation_id
# -------------------------

def test_get_by_reservation_id_returns_reservation():
    repository, session = create_repository()

    reservation = create_reservation()

    model = SQLAlchemyRoomAvailabilityRepository._to_model(
        reservation
    )

    session.scalar.return_value = model

    result = repository.get_by_reservation_id(
        reservation.reservation_id
    )

    assert isinstance(result, RoomAvailability)

    assert result.reservation_id == reservation.reservation_id
    assert result.room_id == reservation.room_id

    session.scalar.assert_called_once()


def test_get_by_reservation_id_returns_none():
    repository, session = create_repository()

    session.scalar.return_value = None

    result = repository.get_by_reservation_id(
        ReservationId.generate()
    )

    assert result is None


# -------------------------
# find_active_overlapping
# -------------------------

def test_find_active_overlapping_returns_reservations():
    repository, session = create_repository()

    reservation = create_reservation()

    model = SQLAlchemyRoomAvailabilityRepository._to_model(
        reservation
    )

    session.scalars.return_value.all.return_value = [model]

    result = repository.find_active_overlapping(
        room_id=reservation.room_id,
        date_range=reservation.date_range,
    )

    assert len(result) == 1
    assert result[0].reservation_id == reservation.reservation_id

    session.scalars.assert_called_once()


def test_find_active_overlapping_returns_empty_list():
    repository, session = create_repository()

    session.scalars.return_value.all.return_value = []

    result = repository.find_active_overlapping(
        room_id=RoomId(uuid4()),
        date_range=DateRange(
            date(2026, 11, 22),
            date(2026, 11, 25),
        ),
    )

    assert result == []


# -------------------------
# get_expired_reservations
# -------------------------

def test_get_expired_reservations_returns_reservations():
    repository, session = create_repository()

    now = datetime.now(timezone.utc)

    reservation = create_reservation(
        created_at=now - timedelta(minutes=20),
        expires_at=now - timedelta(minutes=5),
    )

    model = SQLAlchemyRoomAvailabilityRepository._to_model(
        reservation
    )

    session.scalars.return_value.all.return_value = [model]

    result = repository.get_expired_reservations(now)

    assert len(result) == 1
    assert result[0].reservation_id == reservation.reservation_id

    session.scalars.assert_called_once()


def test_get_expired_reservations_returns_empty_list():
    repository, session = create_repository()

    session.scalars.return_value.all.return_value = []

    result = repository.get_expired_reservations(
        datetime.now(timezone.utc)
    )

    assert result == []


# -------------------------
# update
# -------------------------

def test_update_reservation():
    repository, session = create_repository()

    reservation = create_reservation(
        status=AvailabilityStatus.CONFIRMED
    )

    model = Mock()

    session.scalar.return_value = model

    repository.update(reservation)

    assert model.status == AvailabilityStatus.CONFIRMED
    assert model.expires_at == reservation.expires_at
    assert model.updated_at == reservation.updated_at

    session.scalar.assert_called_once()
    session.flush.assert_called_once()


def test_update_missing_reservation_raises_error():
    repository, session = create_repository()

    reservation = create_reservation()

    session.scalar.return_value = None

    import pytest

    with pytest.raises(
        ValueError,
        match="Reservation not found",
    ):
        repository.update(reservation)

    session.flush.assert_not_called()