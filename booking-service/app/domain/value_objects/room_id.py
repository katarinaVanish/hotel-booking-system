
from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class RoomId:
    value: UUID

    def __post_init__(self):
        if not isinstance(self.value, UUID):
            raise ValueError("RoomId must contain a valid UUID")