from dataclasses import dataclass, field
from uuid import UUID, uuid4


@dataclass(frozen=True)
class ReservationId:
    value: UUID = field(default_factory=uuid4)

    def __post_init__(self):
        if not isinstance(self.value, UUID):
            raise ValueError("ReservationId must contain a valid UUID")

    @classmethod
    def generate(cls) -> "ReservationId":
        return cls()