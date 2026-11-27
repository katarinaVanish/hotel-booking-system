class BookingError(Exception):
    """Base exception for Booking Service."""
    pass


class BookingNotFoundError(BookingError):
    pass


class InvalidBookingStateError(BookingError):
    pass


class InvalidStayPeriodError(BookingError):
    pass


class InvalidBookingPriceError(BookingError):
    pass


class PaymentRequiredError(BookingError):
    pass


class BookingCancellationError(BookingError):
    pass