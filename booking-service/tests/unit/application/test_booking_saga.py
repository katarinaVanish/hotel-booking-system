
from unittest.mock import Mock
from uuid import uuid4

import pytest

from app.application.sagas.booking_saga import BookingSagaOrchestrator
from app.domain.value_objects.booking_status import BookingStatus


@pytest.fixture
def saga_dependencies():
    repository = Mock()
    availability = Mock()
    payment = Mock()
    outbox = Mock()

    reservation_id = uuid4()
    payment_id = uuid4()

    availability.reserve_room.return_value = Mock(
        reservation_id=reservation_id,
    )
    payment.process_payment.return_value = payment_id

    return (
        repository,
        availability,
        payment,
        outbox,
        reservation_id,
        payment_id,
    )


def test_booking_saga_success(booking_data, saga_dependencies):
    (
        repository,
        availability,
        payment,
        outbox,
        reservation_id,
        payment_id,
    ) = saga_dependencies

    saved_bookings = {}

    def save_booking(value):
        saved_bookings[value.booking_id] = value

    def get_booking(booking_id):
        return saved_bookings.get(booking_id)

    repository.add.side_effect = save_booking
    repository.get_by_id.side_effect = get_booking

    saga = BookingSagaOrchestrator(
        repository,
        availability,
        payment,
        outbox,
    )

    result = saga.execute(booking_data)

    assert result.booking_id in {
        booking_id.value for booking_id in saved_bookings
    }
    assert result.reservation_id == reservation_id
    assert result.payment_id == payment_id
    assert result.status == "CONFIRMED"

    saved_booking = next(iter(saved_bookings.values()))

    assert saved_booking.status == BookingStatus.CONFIRMED
    assert saved_booking.payment_id == payment_id

    availability.reserve_room.assert_called_once()
    payment.process_payment.assert_called_once()
    availability.confirm_reservation.assert_called_once_with(
        reservation_id
    )
    repository.add.assert_called_once()
    repository.update.assert_called_once_with(saved_booking)
    outbox.add.assert_called_once()

    availability.release_reservation.assert_not_called()
    payment.refund_payment.assert_not_called()


def test_booking_saga_outbox_payload(
    booking_data,
    saga_dependencies,
):
    (
        repository,
        availability,
        payment,
        outbox,
        reservation_id,
        payment_id,
    ) = saga_dependencies

    saved_bookings = {}

    repository.add.side_effect = (
        lambda value: saved_bookings.__setitem__(
            value.booking_id,
            value,
        )
    )
    repository.get_by_id.side_effect = (
        lambda booking_id: saved_bookings.get(booking_id)
    )

    saga = BookingSagaOrchestrator(
        repository,
        availability,
        payment,
        outbox,
    )

    result = saga.execute(booking_data)

    kwargs = outbox.add.call_args.kwargs

    assert kwargs["aggregate_type"] == "Booking"
    assert kwargs["aggregate_id"] == result.booking_id
    assert kwargs["event_type"] == "BookingConfirmed"

    payload = kwargs["payload"]

    assert payload["booking_id"] == str(result.booking_id)
    assert payload["user_id"] == str(booking_data.user_id)
    assert payload["room_id"] == str(booking_data.room_id)
    assert payload["reservation_id"] == str(reservation_id)
    assert payload["payment_id"] == str(payment_id)
    assert payload["check_in"] == booking_data.check_in.isoformat()
    assert payload["check_out"] == booking_data.check_out.isoformat()
    assert payload["total_price"] == str(booking_data.total_price)
    assert payload["currency"] == booking_data.currency


def test_saga_reservation_error(
    booking_data,
    saga_dependencies,
):
    (
        repository,
        availability,
        payment,
        outbox,
        _,
        _,
    ) = saga_dependencies

    availability.reserve_room.side_effect = RuntimeError(
        "Availability unavailable"
    )

    saga = BookingSagaOrchestrator(
        repository,
        availability,
        payment,
        outbox,
    )

    with pytest.raises(
        RuntimeError,
        match="Saga failed at room reservation step",
    ):
        saga.execute(booking_data)

    repository.add.assert_not_called()
    payment.process_payment.assert_not_called()
    availability.release_reservation.assert_not_called()


def test_saga_booking_creation_error(
    booking_data,
    saga_dependencies,
):
    (
        repository,
        availability,
        payment,
        outbox,
        reservation_id,
        _,
    ) = saga_dependencies

    repository.add.side_effect = RuntimeError(
        "Booking database error"
    )

    saga = BookingSagaOrchestrator(
        repository,
        availability,
        payment,
        outbox,
    )

    with pytest.raises(
        RuntimeError,
        match="Saga failed at booking creation step",
    ):
        saga.execute(booking_data)

    availability.release_reservation.assert_called_once_with(
        reservation_id
    )
    payment.process_payment.assert_not_called()


def test_saga_payment_error_compensates_booking_and_reservation(
    booking_data,
    saga_dependencies,
):
    (
        repository,
        availability,
        payment,
        outbox,
        reservation_id,
        _,
    ) = saga_dependencies

    payment.process_payment.side_effect = RuntimeError(
        "Payment service unavailable"
    )

    saga = BookingSagaOrchestrator(
        repository,
        availability,
        payment,
        outbox,
    )

    # Проверяем вызов компенсации отдельно от её реализации.
    saga._cancel_booking = Mock()

    with pytest.raises(
        RuntimeError,
        match="Saga failed at payment step",
    ):
        saga.execute(booking_data)

    saga._cancel_booking.assert_called_once()
    availability.release_reservation.assert_called_once_with(
        reservation_id
    )
    payment.refund_payment.assert_not_called()
    outbox.add.assert_not_called()


def test_saga_availability_confirmation_error_compensates(
    booking_data,
    saga_dependencies,
):
    (
        repository,
        availability,
        payment,
        outbox,
        reservation_id,
        payment_id,
    ) = saga_dependencies

    saved_bookings = {}

    repository.add.side_effect = (
        lambda value: saved_bookings.__setitem__(
            value.booking_id,
            value,
        )
    )
    repository.get_by_id.side_effect = (
        lambda booking_id: saved_bookings.get(booking_id)
    )

    availability.confirm_reservation.side_effect = RuntimeError(
        "Cannot confirm reservation"
    )

    saga = BookingSagaOrchestrator(
        repository,
        availability,
        payment,
        outbox,
    )

    saga._refund_payment = Mock()
    saga._cancel_booking = Mock()

    with pytest.raises(
        RuntimeError,
        match="Saga failed at reservation confirmation step",
    ):
        saga.execute(booking_data)

    saga._refund_payment.assert_called_once_with(payment_id)
    saga._cancel_booking.assert_called_once()
    availability.release_reservation.assert_called_once_with(
        reservation_id
    )
    outbox.add.assert_not_called()


def test_saga_booking_confirmation_error_compensates(
    booking_data,
    saga_dependencies,
):
    (
        repository,
        availability,
        payment,
        outbox,
        reservation_id,
        payment_id,
    ) = saga_dependencies

    saved_bookings = {}

    repository.add.side_effect = (
        lambda value: saved_bookings.__setitem__(
            value.booking_id,
            value,
        )
    )
    repository.get_by_id.side_effect = (
        lambda booking_id: saved_bookings.get(booking_id)
    )

    repository.update.side_effect = RuntimeError(
        "Booking update failed"
    )

    saga = BookingSagaOrchestrator(
        repository,
        availability,
        payment,
        outbox,
    )

    saga._refund_payment = Mock()
    saga._cancel_booking = Mock()

    with pytest.raises(
        RuntimeError,
        match="Saga failed at booking confirmation step",
    ):
        saga.execute(booking_data)

    saga._refund_payment.assert_called_once_with(payment_id)
    saga._cancel_booking.assert_called_once()
    availability.release_reservation.assert_called_once_with(
        reservation_id
    )


def test_saga_outbox_error_compensates(
    booking_data,
    saga_dependencies,
):
    (
        repository,
        availability,
        payment,
        outbox,
        reservation_id,
        payment_id,
    ) = saga_dependencies

    saved_bookings = {}

    repository.add.side_effect = (
        lambda value: saved_bookings.__setitem__(
            value.booking_id,
            value,
        )
    )
    repository.get_by_id.side_effect = (
        lambda booking_id: saved_bookings.get(booking_id)
    )

    outbox.add.side_effect = RuntimeError("Outbox error")

    saga = BookingSagaOrchestrator(
        repository,
        availability,
        payment,
        outbox,
    )

    saga._refund_payment = Mock()
    saga._cancel_booking = Mock()

    with pytest.raises(
        RuntimeError,
        match="Saga failed at booking confirmation step",
    ):
        saga.execute(booking_data)

    saga._refund_payment.assert_called_once_with(payment_id)
    saga._cancel_booking.assert_called_once()
    availability.release_reservation.assert_called_once_with(
        reservation_id
    )


def test_saga_release_reservation_suppresses_error(
    saga_dependencies,
):
    (
        repository,
        availability,
        payment,
        outbox,
        reservation_id,
        _,
    ) = saga_dependencies

    availability.release_reservation.side_effect = RuntimeError(
        "Release failed"
    )

    saga = BookingSagaOrchestrator(
        repository,
        availability,
        payment,
        outbox,
    )

    # Метод компенсации не должен выбрасывать исключение наружу.
    saga._release_reservation(reservation_id)


def test_saga_refund_payment_suppresses_error(
    saga_dependencies,
):
    (
        repository,
        availability,
        payment,
        outbox,
        _,
        payment_id,
    ) = saga_dependencies

    payment.refund_payment.side_effect = RuntimeError(
        "Refund failed"
    )

    saga = BookingSagaOrchestrator(
        repository,
        availability,
        payment,
        outbox,
    )

    saga._refund_payment(payment_id)
