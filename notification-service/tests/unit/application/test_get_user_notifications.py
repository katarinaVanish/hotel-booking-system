
from app.application.use_cases.get_user_notifications import (
    GetUserNotifications,
)
from app.domain.entities.notification import Notification
from app.domain.value_objects.notification_channel import (
    NotificationChannel,
)
from app.domain.value_objects.notification_status import (
    NotificationStatus,
)


def test_get_user_notifications_success(
    repository,
    user_id,
    notification,
):
    second_notification = Notification(
        user_id=user_id,
        channel=NotificationChannel.EMAIL,
        recipient="user@example.com",
        subject="Payment completed",
        message="Your payment was completed.",
    )

    repository.get_by_user_id.return_value = [
        notification,
        second_notification,
    ]

    use_case = GetUserNotifications(repository)

    result = use_case.execute(user_id)

    assert len(result) == 2

    assert result[0].notification_id == notification.notification_id
    assert result[1].notification_id == second_notification.notification_id

    assert result[0].status == NotificationStatus.PENDING
    assert result[1].status == NotificationStatus.PENDING

    repository.get_by_user_id.assert_called_once_with(user_id)


def test_get_user_notifications_empty_list(repository, user_id):
    repository.get_by_user_id.return_value = []

    use_case = GetUserNotifications(repository)

    result = use_case.execute(user_id)

    assert result == []

    repository.get_by_user_id.assert_called_once_with(user_id)


def test_get_user_notifications_does_not_modify_notifications(
    repository,
    user_id,
    notification,
):
    repository.get_by_user_id.return_value = [notification]

    use_case = GetUserNotifications(repository)

    use_case.execute(user_id)

    repository.add.assert_not_called()
    repository.update.assert_not_called()


def test_get_user_notifications_returns_dto_objects(
    repository,
    user_id,
    notification,
):
    repository.get_by_user_id.return_value = [notification]

    use_case = GetUserNotifications(repository)

    result = use_case.execute(user_id)

    assert result[0].notification_id == notification.notification_id
    assert result[0].user_id == user_id
    assert result[0].channel == NotificationChannel.IN_APP
    assert result[0].recipient == notification.recipient
