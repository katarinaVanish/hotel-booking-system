from collections.abc import Generator
from fastapi import Depends
from sqlalchemy.orm import Session

from app.application.use_cases import (
    CheckRoomAvailability,
    ReserveRoom,
    GetReservation,
    ReleaseRoom,
    ConfirmReservation,
    ExpireReservation,
)
from app.infrastructure.persistence.database import SessionLocal
from app.infrastructure.persistence.repositories.room_availability_repository import (
    SQLAlchemyRoomAvailabilityRepository,
)


def get_repository() -> Generator[
    SQLAlchemyRoomAvailabilityRepository, None, None
]:
    db: Session = SessionLocal()

    try:
        repository = SQLAlchemyRoomAvailabilityRepository(db)
        yield repository
        # Фиксируем транзакцию после успешного выполнения маршрута.
        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def get_check_room_availability(repository=Depends(get_repository)):
    return CheckRoomAvailability(repository)


def get_reserve_room(repository=Depends(get_repository)):
    return ReserveRoom(repository)


def get_get_reservation(repository=Depends(get_repository)):
    return GetReservation(repository)


def get_release_room(repository=Depends(get_repository)):
    return ReleaseRoom(repository)


def get_confirm_reservation(repository=Depends(get_repository)):
    return ConfirmReservation(repository)


def get_expire_reservation(repository=Depends(get_repository)):
    return ExpireReservation(repository)