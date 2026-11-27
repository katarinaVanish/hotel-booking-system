import json
import logging

from uuid import UUID

from redis import Redis
from redis.exceptions import RedisError

from app.config.settings import settings
from app.domain.entities.room import Room
from app.domain.repositories.room_repository import RoomRepository


logger = logging.getLogger(__name__)


class CachedRoomRepository(RoomRepository):

    LIST_KEY = "rooms:all"
    KEY_PREFIX = "rooms:"

    def __init__(
        self,
        repository: RoomRepository,
        redis_client: Redis,
    ):
        self.repository = repository
        self.redis = redis_client
        self.ttl = settings.REDIS_CACHE_TTL

    @staticmethod
    def _serialize(room: Room) -> dict:
        return {
            "id": str(room.id),
            "hotel_id": str(room.hotel_id),
            "room_type_id": str(room.room_type_id),
            "room_number": room.room_number,
            "floor": room.floor,
            "is_active": room.is_active,
        }

    @staticmethod
    def _deserialize(data: dict) -> Room:
        return Room(
            id=UUID(data["id"]),
            hotel_id=UUID(data["hotel_id"]),
            room_type_id=UUID(data["room_type_id"]),
            room_number=data["room_number"],
            floor=data["floor"],
            is_active=data["is_active"],
        )

    def _item_key(self, room_id: UUID) -> str:
        return f"{self.KEY_PREFIX}{room_id}"

    def get_by_id(self, room_id: UUID) -> Room | None:
        try:
            cached = self.redis.get(self._item_key(room_id))

            if cached is not None:
                logger.info("Cache HIT: room %s", room_id)
                return self._deserialize(json.loads(cached))

        except (RedisError, ValueError, TypeError, KeyError) as error:
            logger.warning("Room cache read failed: %s", error)

        logger.info("Cache MISS: room %s", room_id)

        room = self.repository.get_by_id(room_id)

        if room is not None:
            try:
                self.redis.setex(
                    self._item_key(room_id),
                    self.ttl,
                    json.dumps(self._serialize(room)),
                )
            except RedisError as error:
                logger.warning("Room cache write failed: %s", error)

        return room

    def get_all(self) -> list[Room]:
        try:
            cached = self.redis.get(self.LIST_KEY)

            if cached is not None:
                logger.info("Cache HIT: rooms list")
                return [
                    self._deserialize(item)
                    for item in json.loads(cached)
                ]

        except (RedisError, ValueError, TypeError, KeyError) as error:
            logger.warning("Rooms list cache read failed: %s", error)

        logger.info("Cache MISS: rooms list")

        rooms = self.repository.get_all()

        try:
            data = [
                self._serialize(room)
                for room in rooms
            ]

            self.redis.setex(
                self.LIST_KEY,
                self.ttl,
                json.dumps(data),
            )

        except (RedisError, TypeError, ValueError) as error:
            logger.warning("Rooms list cache write failed: %s", error)

        return rooms

    def add(self, room: Room) -> None:
        self.repository.add(room)
        self.invalidate_cache(room.id)

    def update(self, room: Room) -> bool:
        updated = self.repository.update(room)

        if updated:
            self.invalidate_cache(room.id)

        return updated

    def delete(self, room_id: UUID) -> bool:
        deleted = self.repository.delete(room_id)

        if deleted:
            self.invalidate_cache(room_id)

        return deleted

    def invalidate_cache(self, room_id: UUID | None = None) -> None:
        keys = [self.LIST_KEY]

        if room_id is not None:
            keys.append(self._item_key(room_id))

        try:
            self.redis.delete(*keys)
            logger.info("Room cache invalidated: %s", keys)

        except RedisError as error:
            logger.warning("Room cache invalidation failed: %s", error)