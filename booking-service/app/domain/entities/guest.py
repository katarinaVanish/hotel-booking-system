from dataclasses import dataclass, field
from uuid import UUID, uuid4


@dataclass
class Guest:
    full_name: str
    email: str
    phone: str | None = None

    guest_id: UUID = field(default_factory=uuid4)

    def __post_init__(self):
        if not self.full_name.strip():
            raise ValueError("Guest full_name cannot be empty")

        if not self.email.strip() or "@" not in self.email:
            raise ValueError("Guest email is invalid")

        if self.phone is not None and not self.phone.strip():
            self.phone = None