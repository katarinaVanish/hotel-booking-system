from dataclasses import dataclass

from app.domain.exceptions.domain_exceptions import InvalidEmailError

@dataclass(frozen=True)
class Email:
    value: str

    def __post_init__(self):
        normalized = self.value.strip().lower()

        if (
            not normalized
            or "@" not in normalized
            or normalized.startswith("@")
            or normalized.endswith("@")
        ):
            raise InvalidEmailError("Invalid email address")

        object.__setattr__(self, "value", normalized)

    def __str__(self):
        return self.value