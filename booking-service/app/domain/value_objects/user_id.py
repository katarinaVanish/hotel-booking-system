
from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class UserId:
    value: UUID

    def __post_init__(self):
        if not isinstance(self.value, UUID):
            raise ValueError("UserId must contain a valid UUID")