
from dataclasses import dataclass, field
from uuid import UUID, uuid4


@dataclass(frozen=True)
class BookingId:
    value: UUID = field(default_factory=uuid4)

    def __post_init__(self):
        if not isinstance(self.value, UUID):
            raise ValueError("BookingId must contain a valid UUID")

    @classmethod
    def generate(cls) -> "BookingId":
        return cls()