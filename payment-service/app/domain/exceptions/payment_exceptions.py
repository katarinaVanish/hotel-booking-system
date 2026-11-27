class PaymentError(Exception):
    pass


class PaymentNotFoundError(PaymentError):
    pass


class InvalidPaymentStateError(PaymentError):
    pass


class PaymentAlreadyExistsError(PaymentError):
    pass


class PaymentProviderError(PaymentError):
    pass