
import pytest
from unittest.mock import call

from app.application.use_cases.create_notification import (
    CreateNotification,
)
from app.domain.value_objects.notification_status import (
    NotificationStatus,
)
from app.domain.exceptions.notification_exceptions import (
    NotificationDeliveryError,
)
from app.domain.events.notification_events import (
    NotificationCreated,
    NotificationSent,
    NotificationFailed,
)


def test_create_notification_success(
    repository,
    notification_sender,
    event_publisher,
    create_notification_dto,
):
    use_case = CreateNotification(
        repository,
        notification_sender,
        event_publisher,
    )

    result = use_case.execute(create_notification_dto)

    assert result.user_id == create_notification_dto.user_id
    assert result.channel == create_notification_dto.channel
    assert result.recipient == create_notification_dto.recipient
    assert result.subject == create_notification_dto.subject
    assert result.message == create_notification_dto.message

    assert result.status == NotificationStatus.SENT
    assert result.event_type == create_notification_dto.event_type
    assert result.booking_id == create_notification_dto.booking_id
    assert result.provider_message_id == "provider-123"
    assert result.failure_reason is None
    assert result.sent_at is not None

    repository.add.assert_called_once()
    repository.update.assert_called_once()

    notification_sender.send.assert_called_once()

    assert event_publisher.publish.call_count == 2

    published_events = [
        call_args.args[0]
        for call_args in event_publisher.publish.call_args_list
    ]

    assert isinstance(published_events[0], NotificationCreated)
    assert isinstance(published_events[1], NotificationSent)


def test_notification_is_saved_before_sending(
    repository,
    notification_sender,
    event_publisher,
    create_notification_dto,
):
    def check_pending(notification):
        assert notification.status == NotificationStatus.PENDING

    repository.add.side_effect = check_pending

    use_case = CreateNotification(
        repository,
        notification_sender,
        event_publisher,
    )

    result = use_case.execute(create_notification_dto)

    assert result.status == NotificationStatus.SENT



def test_notification_created_event_is_published_before_sending(
    repository,
    notification_sender,
    event_publisher,
    create_notification_dto,
):
    from app.application.dto.notification_dto import (
        NotificationDeliveryResultDTO,
    )
    from app.domain.events.notification_events import NotificationCreated

    def check_created_event(notification):
        event_publisher.publish.assert_called_once()

        event = event_publisher.publish.call_args.args[0]
        assert isinstance(event, NotificationCreated)

        return NotificationDeliveryResultDTO(
            provider_message_id="provider-123"
        )

    notification_sender.send.side_effect = check_created_event

    use_case = CreateNotification(
        repository,
        notification_sender,
        event_publisher,
    )

    result = use_case.execute(create_notification_dto)

    assert result.status == NotificationStatus.SENT
    assert event_publisher.publish.call_count == 2



def test_create_notification_sender_failure(
    repository,
    notification_sender,
    event_publisher,
    create_notification_dto,
):
    notification_sender.send.side_effect = Exception(
        "SMTP server unavailable"
    )

    use_case = CreateNotification(
        repository,
        notification_sender,
        event_publisher,
    )

    with pytest.raises(
        NotificationDeliveryError,
        match="Notification delivery failed",
    ):
        use_case.execute(create_notification_dto)

    repository.add.assert_called_once()
    repository.update.assert_called_once()

    notification = repository.add.call_args.args[0]

    assert notification.status == NotificationStatus.FAILED
    assert notification.failure_reason == "SMTP server unavailable"

    assert event_publisher.publish.call_count == 2

    published_events = [
        call_args.args[0]
        for call_args in event_publisher.publish.call_args_list
    ]

    assert isinstance(published_events[0], NotificationCreated)
    assert isinstance(published_events[1], NotificationFailed)


def test_create_notification_publishes_failure_reason(
    repository,
    notification_sender,
    event_publisher,
    create_notification_dto,
):
    notification_sender.send.side_effect = RuntimeError(
        "Connection timeout"
    )

    use_case = CreateNotification(
        repository,
        notification_sender,
        event_publisher,
    )

    with pytest.raises(NotificationDeliveryError):
        use_case.execute(create_notification_dto)

    failed_event = event_publisher.publish.call_args_list[1].args[0]

    assert isinstance(failed_event, NotificationFailed)
    assert failed_event.reason == "Connection timeout"


def test_create_notification_does_not_mark_sent_notification_as_failed(
    repository,
    notification_sender,
    event_publisher,
    create_notification_dto,
):
    # Отправка прошла успешно, но публикация NotificationSent завершилась ошибкой.
    event_publisher.publish.side_effect = [
        None,
        RuntimeError("Event broker unavailable"),
    ]

    use_case = CreateNotification(
        repository,
        notification_sender,
        event_publisher,
    )

    with pytest.raises(NotificationDeliveryError):
        use_case.execute(create_notification_dto)

    notification = repository.add.call_args.args[0]

    assert notification.status == NotificationStatus.SENT
    assert notification.failure_reason is None

    # Уведомление сохраняется после успешной отправки.
    repository.update.assert_called_once()


def test_create_notification_created_event_publish_error(
    repository,
    notification_sender,
    event_publisher,
    create_notification_dto,
):
    event_publisher.publish.side_effect = RuntimeError(
        "Event broker unavailable"
    )

    use_case = CreateNotification(
        repository,
        notification_sender,
        event_publisher,
    )

    # Публикация NotificationCreated находится вне try-блока.
    # Поэтому ошибка не преобразуется в NotificationDeliveryError.
    with pytest.raises(RuntimeError, match="Event broker unavailable"):
        use_case.execute(create_notification_dto)

    repository.add.assert_called_once()
    notification_sender.send.assert_not_called()
    repository.update.assert_not_called()


def test_create_notification_returns_notification_dto(
    repository,
    notification_sender,
    event_publisher,
    create_notification_dto,
):
    use_case = CreateNotification(
        repository,
        notification_sender,
        event_publisher,
    )

    result = use_case.execute(create_notification_dto)

    assert result.notification_id is not None
    assert result.created_at is not None
    assert result.sent_at is not None
    assert result.read_at is None
