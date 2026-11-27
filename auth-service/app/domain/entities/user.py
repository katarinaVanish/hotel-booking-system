from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID, uuid4

from app.domain.value_objects.email import Email
from app.domain.value_objects.password_hash import PasswordHash
from app.domain.value_objects.user_role import UserRole


@dataclass
class User:
    email: Email
    password_hash: PasswordHash
    role: UserRole = UserRole.CUSTOMER
    id: UUID = field(default_factory=uuid4)
    is_blocked: bool = False
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    def block(self):
        self.is_blocked = True

    def unblock(self):
        self.is_blocked = False

    def change_role(self, new_role: UserRole):
        self.role = new_role

    def ensure_not_blocked(self):
        if self.is_blocked:
            from app.domain.exceptions.domain_exceptions import UserBlockedError
            raise UserBlockedError("User is blocked")