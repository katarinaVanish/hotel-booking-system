
class DomainError(Exception):
    pass


class InvalidEmailError(DomainError):
    pass


class UserAlreadyExistsError(DomainError):
    pass


class UserNotFoundError(DomainError):
    pass


class InvalidCredentialsError(DomainError):
    pass


class UserBlockedError(DomainError):
    pass


class InvalidUserRoleError(DomainError):
    pass