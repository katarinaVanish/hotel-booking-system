class NotificationError(Exception):
    pass


class NotificationNotFoundError(NotificationError):
    pass


class InvalidNotificationStateError(NotificationError):
    pass


class NotificationDeliveryError(NotificationError):
    pass