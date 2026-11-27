from uuid import UUID

from fastapi import APIRouter, Depends, status

from app.application.dto.notification_dto import CreateNotificationDTO

from app.application.use_cases.create_notification import CreateNotification
from app.application.use_cases.get_notification import GetNotification
from app.application.use_cases.get_user_notifications import GetUserNotifications
from app.application.use_cases.mark_notification_as_read import MarkNotificationAsRead

from app.presentation.api.schemas import (
    CreateNotificationRequest,
    NotificationResponse,
)

from app.presentation.api.dependencies import (
    get_create_notification,
    get_get_notification,
    get_get_user_notifications,
    get_mark_notification_as_read,
)


router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"],
)


@router.post(
    "",
    response_model=NotificationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create and send notification",
)
def create_notification(
    request: CreateNotificationRequest,
    use_case: CreateNotification = Depends(get_create_notification),
):
    dto = CreateNotificationDTO(
        user_id=request.user_id,
        channel=request.channel,
        recipient=request.recipient,
        subject=request.subject,
        message=request.message,
        event_type=request.event_type,
        booking_id=request.booking_id,
    )

    result = use_case.execute(dto)

    return NotificationResponse.model_validate(result)


@router.get(
    "/{notification_id}",
    response_model=NotificationResponse,
    summary="Get notification by ID",
)
def get_notification(
    notification_id: UUID,
    use_case: GetNotification = Depends(get_get_notification),
):
    result = use_case.execute(notification_id)

    return NotificationResponse.model_validate(result)


@router.get(
    "/user/{user_id}",
    response_model=list[NotificationResponse],
    summary="Get user's notifications",
)
def get_user_notifications(
    user_id: UUID,
    use_case: GetUserNotifications = Depends(get_get_user_notifications),
):
    results = use_case.execute(user_id)

    return [
        NotificationResponse.model_validate(item)
        for item in results
    ]


@router.patch(
    "/{notification_id}/read",
    response_model=NotificationResponse,
    summary="Mark notification as read",
)
def mark_notification_as_read(
    notification_id: UUID,
    use_case: MarkNotificationAsRead = Depends(
        get_mark_notification_as_read
    ),
):
    result = use_case.execute(notification_id)

    return NotificationResponse.model_validate(result)