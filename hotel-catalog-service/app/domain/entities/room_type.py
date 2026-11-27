from dataclasses import dataclass, field
from uuid import UUID, uuid4


@dataclass
class RoomType:
    name: str
    description: str
    max_guests: int

    id: UUID = field(default_factory=uuid4)

    def update(
        self,
        name: str,
        description: str,
        max_guests: int,
    ) -> None:
        self.name = name
        self.description = description
        self.max_guests = max_guests