from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from app.presentation.api.schemas import (
    UserResponse,
    ChangeRoleRequest
)

from app.presentation.api.dependencies import (
    get_get_user,
    get_change_user_role,
    get_block_user,
    get_unblock_user,
    require_admin
)

from app.domain.exceptions.domain_exceptions import (
    UserNotFoundError,
    InvalidUserRoleError
)


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


@router.get(
    "/{user_id}",
    response_model=UserResponse
)
def get_user(
    user_id: UUID,
    use_case=Depends(get_get_user),
    current_admin=Depends(require_admin)
):
    try:
        return use_case.execute(user_id)

    except UserNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        ) from exc


@router.put(
    "/{user_id}/role",
    response_model=UserResponse
)
def change_role(
    user_id: UUID,
    request: ChangeRoleRequest,
    use_case=Depends(get_change_user_role),
    current_admin=Depends(require_admin)
):
    try:
        return use_case.execute(
            user_id=user_id,
            new_role=request.role.value
        )

    except UserNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        ) from exc

    except InvalidUserRoleError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc


@router.post(
    "/{user_id}/block",
    response_model=UserResponse
)
def block_user(
    user_id: UUID,
    use_case=Depends(get_block_user),
    current_admin=Depends(require_admin)
):
    try:
        return use_case.execute(user_id)

    except UserNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        ) from exc


@router.post(
    "/{user_id}/unblock",
    response_model=UserResponse
)
def unblock_user(
    user_id: UUID,
    use_case=Depends(get_unblock_user),
    current_admin=Depends(require_admin)
):
    try:
        return use_case.execute(user_id)

    except UserNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        ) from exc