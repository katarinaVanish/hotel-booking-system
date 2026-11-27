from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from app.application.use_cases.create_room import CreateRoom
from app.application.use_cases.update_room import UpdateRoom
from app.application.use_cases.deactivate_room import DeactivateRoom
from app.application.use_cases.get_rooms import GetRooms
from app.application.use_cases.get_room import GetRoom

from app.presentation.api.dependencies import (
    get_get_rooms,
    get_get_room,
)

from app.presentation.api.dependencies import (
    get_create_room,
    get_update_room,
    get_deactivate_room,
)

from app.presentation.api.schemas import (
    RoomCreate,
    RoomUpdate,
    RoomResponse,
)


router = APIRouter(
    prefix="/rooms",
    tags=["Rooms"],
)


@router.post(
    "",
    response_model=RoomResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_room(
    room_data: RoomCreate,
    use_case: CreateRoom = Depends(get_create_room),
):
    try:
        return use_case.execute(
            hotel_id=room_data.hotel_id,
            room_type_id=room_data.room_type_id,
            room_number=room_data.room_number,
            floor=room_data.floor,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.put(
    "/{room_id}",
    response_model=RoomResponse,
)
def update_room(
    room_id: UUID,
    room_data: RoomUpdate,
    use_case: UpdateRoom = Depends(get_update_room),
):
    try:
        return use_case.execute(
            room_id=room_id,
            room_type_id=room_data.room_type_id,
            room_number=room_data.room_number,
            floor=room_data.floor,
        )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found",
        )


@router.patch(
    "/{room_id}/deactivate",
    response_model=RoomResponse,
)
def deactivate_room(
    room_id: UUID,
    use_case: DeactivateRoom = Depends(get_deactivate_room),
):
    try:
        return use_case.execute(room_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found",
        )


@router.get(
    "",
    response_model=list[RoomResponse],
)
def get_rooms(
    use_case: GetRooms = Depends(get_get_rooms),
):
    return use_case.execute()


@router.get(
    "/{room_id}",
    response_model=RoomResponse,
)
def get_room(
    room_id: UUID,
    use_case: GetRoom = Depends(get_get_room),
):
    try:
        return use_case.execute(room_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found",
        )