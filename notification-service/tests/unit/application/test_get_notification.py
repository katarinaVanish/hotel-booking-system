
import pytest
from uuid import uuid4

from app.application.use_cases.get_notification import (
    GetNotification,
)
from app.domain.exceptions.notification_exceptions import (
    NotificationNotFoundError,
)
from app.domain.value_objects.notification_status import (
    NotificationStatus,
)


def test_get_notification_success(repository, notification):
    repository.get_by_id.return_value = notification

    use_case = GetNotification(repository)

    result = use_case.execute(notification.notification_id)

    assert result.notification_id == notification.notification_id
    assert result.user_id == notification.user_id
    assert result.recipient == notification.recipient
    assert result.subject == notification.subject
    assert result.message == notification.message
    assert result.status == NotificationStatus.PENDING

    repository.get_by_id.assert_called_once_with(
        notification.notification_id
    )


def test_get_notification_not_found(repository):
    notification_id = uuid4()
    repository.get_by_id.return_value = None

    use_case = GetNotification(repository)

    with pytest.raises(
        NotificationNotFoundError,
        match="was not found",
    ):
        use_case.execute(notification_id)

    repository.get_by_id.assert_called_once_with(notification_id)


def test_get_notification_does_not_modify_notification(
    repository,
    notification,
):
    repository.get_by_id.return_value = notification

    use_case = GetNotification(repository)

    use_case.execute(notification.notification_id)

    repository.update.assert_not_called()
    repository.add.assert_not_called()
