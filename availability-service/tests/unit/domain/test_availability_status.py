from app.domain.value_objects.availability_status import (
    AvailabilityStatus,
)


def test_availability_status_values():
    assert AvailabilityStatus.RESERVED.value == "RESERVED"
    assert AvailabilityStatus.CONFIRMED.value == "CONFIRMED"
    assert AvailabilityStatus.RELEASED.value == "RELEASED"
    assert AvailabilityStatus.EXPIRED.value == "EXPIRED"


def test_reserved_status_occupies_room():
    assert AvailabilityStatus.RESERVED.occupies_room is True


def test_confirmed_status_occupies_room():
    assert AvailabilityStatus.CONFIRMED.occupies_room is True


def test_released_status_does_not_occupy_room():
    assert AvailabilityStatus.RELEASED.occupies_room is False


def test_expired_status_does_not_occupy_room():
    assert AvailabilityStatus.EXPIRED.occupies_room is False