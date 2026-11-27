from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.domain.entities.user import User
from app.domain.value_objects.email import Email
from app.domain.value_objects.password_hash import PasswordHash
from app.domain.value_objects.user_role import UserRole
from app.domain.repositories.user_repository import UserRepository
from app.domain.exceptions.domain_exceptions import (
    UserAlreadyExistsError
)

from app.infrastructure.persistence.database import SessionLocal
from app.infrastructure.persistence.user_model import UserModel


class SQLAlchemyUserRepository(UserRepository):

    def _to_domain(self, model: UserModel) -> User:
        """
        Преобразование SQLAlchemy-модели в доменную сущность.
        """

        return User(
            id=model.id,
            email=Email(model.email),
            password_hash=PasswordHash(model.password_hash),
            role=UserRole(model.role),
            is_blocked=model.is_blocked,
            created_at=model.created_at
        )

    def add(self, user: User) -> None:
        """
        Добавление пользователя в PostgreSQL.
        """

        with SessionLocal() as session:
            model = UserModel(
                id=user.id,
                email=user.email.value,
                password_hash=user.password_hash.value,
                role=user.role.value,
                is_blocked=user.is_blocked,
                created_at=user.created_at
            )

            session.add(model)

            try:
                session.commit()

            except IntegrityError as exc:
                session.rollback()

                raise UserAlreadyExistsError(
                    "User with this email already exists"
                ) from exc

    def get_by_id(self, user_id: UUID) -> User | None:
        """
        Получение пользователя по UUID.
        """

        with SessionLocal() as session:
            statement = select(UserModel).where(
                UserModel.id == user_id
            )

            model = session.scalar(statement)

            if model is None:
                return None

            return self._to_domain(model)

    def get_by_email(self, email: Email) -> User | None:
        """
        Получение пользователя по email.
        """

        with SessionLocal() as session:
            statement = select(UserModel).where(
                UserModel.email == email.value
            )

            model = session.scalar(statement)

            if model is None:
                return None

            return self._to_domain(model)

    def update(self, user: User) -> None:
        """
        Обновление данных пользователя.
        """

        with SessionLocal() as session:
            model = session.get(UserModel, user.id)

            if model is None:
                raise ValueError("User does not exist")

            model.email = user.email.value
            model.password_hash = user.password_hash.value
            model.role = user.role.value
            model.is_blocked = user.is_blocked
            model.created_at = user.created_at

            session.commit()