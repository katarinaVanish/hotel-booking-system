from abc import ABC, abstractmethod
from uuid import UUID


class TokenService(ABC):

    @abstractmethod
    def create_access_token(
        self,
        user_id: UUID,
        role: str
    ) -> str:
        pass

    @abstractmethod
    def verify_access_token(self, token: str) -> dict:
        pass