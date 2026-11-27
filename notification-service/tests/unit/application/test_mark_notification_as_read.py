
import pytest
from uuid import uuid4

from app.application.use_cases.mark_notification_as_read import (
    MarkNotificationAsRead,
)
from app.domain.entities.notification import Notification
from app.domain.value_objects.notification_channel import (
    NotificationChannel,
)
from app.domain.value_objects.notification_status import (
    NotificationStatus,
)
from app.domain.events.notification_events import (
    NotificationRead,
)
from app.domain.exceptions.notification_exceptions import (
    NotificationNotFoundError,
    InvalidNotificationStateError,
)


def test_mark_notification_as_read_success(
    repository,
    event_publisher,
    notification,
):
    notification.mark_as_sent("provider-123")

    repository.get_by_id.return_value = notification

    use_case = MarkNotificationAsRead(
        repository,
        event_publisher,
    )

    result = use_case.execute(notification.notification_id)

    assert result.notification_id == notification.notification_id
    assert result.status == NotificationStatus.READ
    assert result.read_at is not None

    repository.get_by_id.assert_called_once_with(
        notification.notification_id
    )

    repository.update.assert_called_once_with(notification)

    event_publisher.publish.assert_called_once()

    event = event_publisher.publish.call_args.args[0]

    assert isinstance(event, NotificationRead)
    assert event.notification_id == notification.notification_id
    assert event.user_id == notification.user_id


def test_mark_notification_as_read_not_found(
    repository,
    event_publisher,
):
    notification_id = uuid4()
    repository.get_by_id.return_value = None

    use_case = MarkNotificationAsRead(
        repository,
        event_publisher,
    )

    with pytest.raises(
        NotificationNotFoundError,
        match="was not found",
    ):
        use_case.execute(notification_id)

    repository.get_by_id.assert_called_once_with(notification_id)
    repository.update.assert_not_called()
    event_publisher.publish.assert_not_called()


def test_mark_pending_notification_as_read_fails(
    repository,
    event_publisher,
    notification,
):
    repository.get_by_id.return_value = notification

    use_case = MarkNotificationAsRead(
        repository,
        event_publisher,
    )

    with pytest.raises(InvalidNotificationStateError):
        use_case.execute(notification.notification_id)

    repository.update.assert_not_called()
    event_publisher.publish.assert_not_called()


def test_mark_email_notification_as_read_fails(
    repository,
    event_publisher,
    user_id,
):
    email_notification = Notification(
        user_id=user_id,
        channel=NotificationChannel.EMAIL,
        recipient="user@example.com",
        subject="Subject",
        message="Message",
    )

    email_notification.mark_as_sent("provider-123")

    repository.get_by_id.return_value = email_notification

    use_case = MarkNotificationAsRead(
        repository,
        event_publisher,
    )

    with pytest.raises(
        InvalidNotificationStateError,
        match="Only in-app notifications can be marked as read",
    ):
        use_case.execute(email_notification.notification_id)

    repository.update.assert_not_called()
    event_publisher.publish.assert_not_called()


def test_mark_failed_notification_as_read_fails(
    repository,
    event_publisher,
    notification,
):
    notification.mark_as_failed("Delivery error")

    repository.get_by_id.return_value = notification

    use_case = MarkNotificationAsRead(
        repository,
        event_publisher,
    )

    with pytest.raises(InvalidNotificationStateError):
        use_case.execute(notification.notification_id)

    repository.update.assert_not_called()
    event_publisher.publish.assert_not_called()


def test_mark_notification_as_read_does_not_publish_event_on_update_failure(
    repository,
    event_publisher,
    notification,
):
    notification.mark_as_sent("provider-123")

    repository.get_by_id.return_value = notification
    repository.update.side_effect = RuntimeError("Database error")

    use_case = MarkNotificationAsRead(
        repository,
        event_publisher,
    )

    with pytest.raises(RuntimeError, match="Database error"):
        use_case.execute(notification.notification_id)

    event_publisher.publish.assert_not_called()


def test_mark_notification_as_read_publishes_event_after_update(
    repository,
    event_publisher,
    notification,
):
    notification.mark_as_sent("provider-123")

    repository.get_by_id.return_value = notification

    call_order = []

    repository.update.side_effect = lambda obj: call_order.append("update")
    event_publisher.publish.side_effect = lambda event: call_order.append(
        "publish"
    )

    use_case = MarkNotificationAsRead(
        repository,
        event_publisher,
    )

    use_case.execute(notification.notification_id)

    assert call_order == ["update", "publish"]
