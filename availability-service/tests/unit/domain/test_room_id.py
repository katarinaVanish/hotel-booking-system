from uuid import uuid4

import pytest

from app.domain.value_objects.room_id import RoomId


def test_room_id_creation():
    room_uuid = uuid4()

    room_id = RoomId(room_uuid)

    assert room_id.value == room_uuid


def test_room_id_rejects_invalid_value():
    with pytest.raises(
        ValueError,
        match="RoomId must contain a valid UUID",
    ):
        RoomId("not-a-uuid")


def test_room_id_is_immutable():
    room_id = RoomId(uuid4())

    with pytest.raises(AttributeError):
        room_id.value = uuid4()