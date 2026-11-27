
from unittest.mock import MagicMock
from uuid import uuid4

from app.application.dto.notification_dto import (
    CreateNotificationDTO,
    NotificationDeliveryResultDTO,
)
from app.application.use_cases.create_notification import (
    CreateNotification,
)
from app.application.use_cases.get_notification import (
    GetNotification,
)
from app.application.use_cases.get_user_notifications import (
    GetUserNotifications,
)
from app.application.use_cases.mark_notification_as_read import (
    MarkNotificationAsRead,
)
from app.domain.value_objects.notification_channel import (
    NotificationChannel,
)
from app.domain.value_objects.notification_status import (
    NotificationStatus,
)
from app.infrastructure.persistence.repositories.sqlalchemy_notification_repository import (
    SQLAlchemyNotificationRepository,
)


def create_use_case_dependencies(db_session):
    repository = SQLAlchemyNotificationRepository(db_session)

    notification_sender = MagicMock()
    notification_sender.send.return_value = (
        NotificationDeliveryResultDTO(
            provider_message_id="integration-provider-123"
        )
    )

    event_publisher = MagicMock()

    return repository, notification_sender, event_publisher


def test_create_notification_and_get_it(db_session):
    repository, sender, publisher = create_use_case_dependencies(
        db_session
    )

    dto = CreateNotificationDTO(
        user_id=uuid4(),
        channel=NotificationChannel.EMAIL,
        recipient="integration@example.com",
        subject="Booking confirmed",
        message="Your booking has been confirmed.",
        event_type="BookingConfirmed",
        booking_id=uuid4(),
    )

    create_use_case = CreateNotification(
        repository,
        sender,
        publisher,
    )

    created = create_use_case.execute(dto)

    assert created.status == NotificationStatus.SENT
    assert created.provider_message_id == "integration-provider-123"

    get_use_case = GetNotification(repository)

    retrieved = get_use_case.execute(created.notification_id)

    assert retrieved.notification_id == created.notification_id
    assert retrieved.user_id == dto.user_id
    assert retrieved.recipient == dto.recipient
    assert retrieved.subject == dto.subject
    assert retrieved.status == NotificationStatus.SENT
    assert retrieved.provider_message_id == "integration-provider-123"


def test_get_user_notifications_after_creation(db_session):
    repository, sender, publisher = create_use_case_dependencies(
        db_session
    )

    user_id = uuid4()

    create_use_case = CreateNotification(
        repository,
        sender,
        publisher,
    )

    first_dto = CreateNotificationDTO(
        user_id=user_id,
        channel=NotificationChannel.EMAIL,
        recipient="integration@example.com",
        subject="First notification",
        message="First message",
    )

    second_dto = CreateNotificationDTO(
        user_id=user_id,
        channel=NotificationChannel.IN_APP,
        recipient="integration@example.com",
        subject="Second notification",
        message="Second message",
    )

    first = create_use_case.execute(first_dto)
    second = create_use_case.execute(second_dto)

    get_user_use_case = GetUserNotifications(repository)

    result = get_user_use_case.execute(user_id)

    assert len(result) == 2

    result_ids = {
        item.notification_id
        for item in result
    }

    assert result_ids == {
        first.notification_id,
        second.notification_id,
    }


def test_mark_notification_as_read_and_get_updated_status(db_session):
    repository, sender, publisher = create_use_case_dependencies(
        db_session
    )

    dto = CreateNotificationDTO(
        user_id=uuid4(),
        channel=NotificationChannel.IN_APP,
        recipient="integration@example.com",
        subject="Booking confirmed",
        message="Your booking has been confirmed.",
    )

    create_use_case = CreateNotification(
        repository,
        sender,
        publisher,
    )

    created = create_use_case.execute(dto)

    assert created.status == NotificationStatus.SENT

    mark_as_read_use_case = MarkNotificationAsRead(
        repository,
        publisher,
    )

    updated = mark_as_read_use_case.execute(
        created.notification_id
    )

    assert updated.status == NotificationStatus.READ
    assert updated.read_at is not None

    get_use_case = GetNotification(repository)

    retrieved = get_use_case.execute(
        created.notification_id
    )

    assert retrieved.status == NotificationStatus.READ
    assert retrieved.read_at is not None


def test_created_notifications_are_isolated_by_user(db_session):
    repository, sender, publisher = create_use_case_dependencies(
        db_session
    )

    create_use_case = CreateNotification(
        repository,
        sender,
        publisher,
    )

    first_user_id = uuid4()
    second_user_id = uuid4()

    first = create_use_case.execute(
        CreateNotificationDTO(
            user_id=first_user_id,
            channel=NotificationChannel.EMAIL,
            recipient="first@example.com",
            subject="First user",
            message="First message",
        )
    )

    create_use_case.execute(
        CreateNotificationDTO(
            user_id=second_user_id,
            channel=NotificationChannel.EMAIL,
            recipient="second@example.com",
            subject="Second user",
            message="Second message",
        )
    )

    get_user_use_case = GetUserNotifications(repository)

    result = get_user_use_case.execute(first_user_id)

    assert len(result) == 1
    assert result[0].notification_id == first.notification_id
    assert result[0].user_id == first_user_id
