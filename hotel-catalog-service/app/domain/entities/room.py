from dataclasses import dataclass, field
from uuid import UUID, uuid4


@dataclass
class Room:
    hotel_id: UUID
    room_type_id: UUID
    room_number: str
    floor: int

    id: UUID = field(default_factory=uuid4)
    is_active: bool = True

    def update(
        self,
        room_type_id: UUID,
        room_number: str,
        floor: int,
    ) -> None:
        self.room_type_id = room_type_id
        self.room_number = room_number
        self.floor = floor

    def deactivate(self) -> None:
        self.is_active = False