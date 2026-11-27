from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from app.application.use_cases.create_room_type import CreateRoomType
from app.application.use_cases.update_room_type import UpdateRoomType
from app.application.use_cases.get_room_types import GetRoomTypes
from app.application.use_cases.get_room_type import GetRoomType


from app.presentation.api.dependencies import (
    get_create_room_type,
    get_update_room_type,
    get_get_room_types,
    get_get_room_type,
)

from app.presentation.api.schemas import (
    RoomTypeCreate,
    RoomTypeUpdate,
    RoomTypeResponse,
)


router = APIRouter(
    prefix="/room-types",
    tags=["Room Types"],
)


@router.post(
    "",
    response_model=RoomTypeResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_room_type(
    room_type_data: RoomTypeCreate,
    use_case: CreateRoomType = Depends(get_create_room_type),
):
    return use_case.execute(
        name=room_type_data.name,
        description=room_type_data.description,
        max_guests=room_type_data.max_guests,
    )


@router.put(
    "/{room_type_id}",
    response_model=RoomTypeResponse,
)
def update_room_type(
    room_type_id: UUID,
    room_type_data: RoomTypeUpdate,
    use_case: UpdateRoomType = Depends(get_update_room_type),
):
    try:
        return use_case.execute(
            room_type_id=room_type_id,
            name=room_type_data.name,
            description=room_type_data.description,
            max_guests=room_type_data.max_guests,
        )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room type not found",
        )


@router.get(
    "",
    response_model=list[RoomTypeResponse],
)
def get_room_types(
    use_case: GetRoomTypes = Depends(get_get_room_types),
):
    return use_case.execute()


@router.get(
    "/{room_type_id}",
    response_model=RoomTypeResponse,
)
def get_room_type(
    room_type_id: UUID,
    use_case: GetRoomType = Depends(get_get_room_type),
):
    try:
        return use_case.execute(room_type_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room type not found",
        )