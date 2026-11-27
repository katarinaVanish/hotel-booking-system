from fastapi import Depends
from sqlalchemy.orm import Session

from app.infrastructure.persistence.database import get_db
from app.infrastructure.persistence.repositories.sqlalchemy_hotel_repository import (
    SQLAlchemyHotelRepository)
from app.infrastructure.persistence.repositories.sqlalchemy_room_type_repository import (
    SQLAlchemyRoomTypeRepository)
from app.infrastructure.persistence.repositories.sqlalchemy_room_repository import (
    SQLAlchemyRoomRepository)
from app.infrastructure.persistence.repositories.sqlalchemy_promotion_repository import (
    SQLAlchemyPromotionRepository)
from app.infrastructure.persistence.repositories.sqlalchemy_review_repository import (
    SQLAlchemyReviewRepository)

from app.infrastructure.cache.redis_client import redis_client
from app.infrastructure.cache.cached_hotel_repository import (
    CachedHotelRepository,
)
from app.infrastructure.cache.redis_client import redis_client
from app.infrastructure.cache.cached_room_type_repository import (
    CachedRoomTypeRepository,
)
from app.infrastructure.cache.cached_room_repository import (
    CachedRoomRepository,
)

from app.application.use_cases.create_hotel import CreateHotel
from app.application.use_cases.get_hotels import GetHotels
from app.application.use_cases.get_hotel import GetHotel
from app.application.use_cases.update_hotel import UpdateHotel
from app.application.use_cases.delete_hotel import DeleteHotel

from app.application.use_cases.create_room_type import CreateRoomType
from app.application.use_cases.update_room_type import UpdateRoomType

from app.application.use_cases.create_room import CreateRoom
from app.application.use_cases.update_room import UpdateRoom
from app.application.use_cases.deactivate_room import DeactivateRoom

from app.application.use_cases.create_promotion import CreatePromotion
from app.application.use_cases.activate_promotion import ActivatePromotion
from app.application.use_cases.deactivate_promotion import DeactivatePromotion

from app.application.use_cases.add_review import AddReview
from app.application.use_cases.edit_review import EditReview
from app.application.use_cases.delete_review import DeleteReview

from app.application.use_cases.get_room_types import GetRoomTypes
from app.application.use_cases.get_room_type import GetRoomType
from app.application.use_cases.get_rooms import GetRooms
from app.application.use_cases.get_room import GetRoom

def get_hotel_repository(db: Session) -> CachedHotelRepository:
    sql_repository = SQLAlchemyHotelRepository(db)

    return CachedHotelRepository(
        repository=sql_repository,
        redis_client=redis_client,
    )


def get_room_type_repository(db: Session) -> CachedRoomTypeRepository:
    sql_repository = SQLAlchemyRoomTypeRepository(db)

    return CachedRoomTypeRepository(
        repository=sql_repository,
        redis_client=redis_client,
    )


def get_room_repository(db: Session) -> CachedRoomRepository:
    sql_repository = SQLAlchemyRoomRepository(db)

    return CachedRoomRepository(
        repository=sql_repository,
        redis_client=redis_client,
    )


def get_create_hotel(
    db: Session = Depends(get_db),
) -> CreateHotel:
    repository = get_hotel_repository(db)
    return CreateHotel(repository)


def get_get_hotels(
    db: Session = Depends(get_db),
) -> GetHotels:
    repository = get_hotel_repository(db)
    return GetHotels(repository)


def get_get_hotel(
    db: Session = Depends(get_db),
) -> GetHotel:
    repository = get_hotel_repository(db)
    return GetHotel(repository)


def get_update_hotel(
    db: Session = Depends(get_db),
) -> UpdateHotel:
    repository = get_hotel_repository(db)
    return UpdateHotel(repository)


def get_delete_hotel(
    db: Session = Depends(get_db),
) -> DeleteHotel:
    repository = get_hotel_repository(db)
    return DeleteHotel(repository)


def get_create_room_type(
    db: Session = Depends(get_db),
) -> CreateRoomType:
    repository = get_room_type_repository(db)
    return CreateRoomType(repository)


def get_update_room_type(
    db: Session = Depends(get_db),
) -> UpdateRoomType:
    repository = get_room_type_repository(db)
    return UpdateRoomType(repository)


def get_get_room_types(
    db: Session = Depends(get_db),
) -> GetRoomTypes:
    repository = get_room_type_repository(db)
    return GetRoomTypes(repository)


def get_get_room_type(
    db: Session = Depends(get_db),
) -> GetRoomType:
    repository = get_room_type_repository(db)
    return GetRoomType(repository)

def get_create_room(
    db: Session = Depends(get_db),
) -> CreateRoom:
    repository = get_room_repository(db)
    return CreateRoom(repository)


def get_update_room(
    db: Session = Depends(get_db),
) -> UpdateRoom:
    repository = get_room_repository(db)
    return UpdateRoom(repository)


def get_deactivate_room(
    db: Session = Depends(get_db),
) -> DeactivateRoom:
    repository = get_room_repository(db)
    return DeactivateRoom(repository)


def get_get_rooms(
    db: Session = Depends(get_db),
) -> GetRooms:
    repository = get_room_repository(db)
    return GetRooms(repository)


def get_get_room(
    db: Session = Depends(get_db),
) -> GetRoom:
    repository = get_room_repository(db)
    return GetRoom(repository)


def get_create_promotion(
    db: Session = Depends(get_db),
) -> CreatePromotion:
    repository = SQLAlchemyPromotionRepository(db)
    return CreatePromotion(repository)


def get_activate_promotion(
    db: Session = Depends(get_db),
) -> ActivatePromotion:
    repository = SQLAlchemyPromotionRepository(db)
    return ActivatePromotion(repository)


def get_deactivate_promotion(
    db: Session = Depends(get_db),
) -> DeactivatePromotion:
    repository = SQLAlchemyPromotionRepository(db)
    return DeactivatePromotion(repository)


def get_add_review(
    db: Session = Depends(get_db),
) -> AddReview:
    repository = SQLAlchemyReviewRepository(db)
    return AddReview(repository)


def get_edit_review(
    db: Session = Depends(get_db),
) -> EditReview:
    repository = SQLAlchemyReviewRepository(db)
    return EditReview(repository)


def get_delete_review(
    db: Session = Depends(get_db),
) -> DeleteReview:
    repository = SQLAlchemyReviewRepository(db)
    return DeleteReview(repository)

