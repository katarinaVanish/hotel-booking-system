from uuid import UUID

from app.domain.repositories.user_repository import UserRepository
from app.domain.exceptions.domain_exceptions import UserNotFoundError


class GetUser:

    def __init__(self, repository: UserRepository):
        self.repository = repository

    def execute(self, user_id: UUID):

        user = self.repository.get_by_id(user_id)

        if not user:
            raise UserNotFoundError("User not found")

        return user