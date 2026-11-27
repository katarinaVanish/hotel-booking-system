class AvailabilityError(Exception):
    pass


class RoomNotAvailableError(AvailabilityError):
    pass


class ReservationNotFoundError(AvailabilityError):
    pass


class ReservationAlreadyConfirmedError(AvailabilityError):
    pass


class ReservationAlreadyReleasedError(AvailabilityError):
    pass


class ReservationExpiredError(AvailabilityError):
    pass


class InvalidReservationStateError(AvailabilityError):
    pass