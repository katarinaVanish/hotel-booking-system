from uuid import UUID

from app.domain.entities.user import User
from app.domain.value_objects.email import Email
from app.domain.repositories.user_repository import UserRepository


class InMemoryUserRepository(UserRepository):

    def __init__(self):
        self.users: dict[UUID, User] = {}

    def add(self, user: User) -> None:
        if self.get_by_email(user.email):
            raise ValueError("Email already exists")

        self.users[user.id] = user

    def get_by_id(self, user_id: UUID) -> User | None:
        return self.users.get(user_id)

    def get_by_email(self, email: Email) -> User | None:

        for user in self.users.values():
            if user.email == email:
                return user

        return None

    def update(self, user: User) -> None:

        if user.id not in self.users:
            raise ValueError("User does not exist")

        self.users[user.id] = user