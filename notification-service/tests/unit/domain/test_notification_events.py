
from datetime import timezone
from uuid import uuid4

from app.domain.events.notification_events import (
    DomainEvent,
    NotificationCreated,
    NotificationSent,
    NotificationFailed,
    NotificationRead,
    create_event,
)


def test_create_notification_created_event():
    notification_id = uuid4()
    user_id = uuid4()

    event = create_event(
        NotificationCreated,
        notification_id=notification_id,
        user_id=user_id,
        channel="EMAIL",
    )

    assert isinstance(event, NotificationCreated)
    assert isinstance(event, DomainEvent)

    assert event.notification_id == notification_id
    assert event.user_id == user_id
    assert event.channel == "EMAIL"

    assert event.event_id is not None
    assert event.occurred_at.tzinfo is not None


def test_create_notification_sent_event():
    notification_id = uuid4()
    user_id = uuid4()

    event = create_event(
        NotificationSent,
        notification_id=notification_id,
        user_id=user_id,
    )

    assert isinstance(event, NotificationSent)
    assert event.notification_id == notification_id
    assert event.user_id == user_id


def test_create_notification_failed_event():
    notification_id = uuid4()
    user_id = uuid4()
    reason = "SMTP server unavailable"

    event = create_event(
        NotificationFailed,
        notification_id=notification_id,
        user_id=user_id,
        reason=reason,
    )

    assert isinstance(event, NotificationFailed)
    assert event.notification_id == notification_id
    assert event.user_id == user_id
    assert event.reason == reason


def test_create_notification_read_event():
    notification_id = uuid4()
    user_id = uuid4()

    event = create_event(
        NotificationRead,
        notification_id=notification_id,
        user_id=user_id,
    )

    assert isinstance(event, NotificationRead)
    assert event.notification_id == notification_id
    assert event.user_id == user_id


def test_events_have_unique_ids():
    user_id = uuid4()

    event1 = create_event(
        NotificationSent,
        notification_id=uuid4(),
        user_id=user_id,
    )

    event2 = create_event(
        NotificationSent,
        notification_id=uuid4(),
        user_id=user_id,
    )

    assert event1.event_id != event2.event_id


def test_events_are_immutable():
    event = create_event(
        NotificationSent,
        notification_id=uuid4(),
        user_id=uuid4(),
    )

    try:
        event.user_id = uuid4()
        assert False, "Event should be immutable"
    except AttributeError:
        pass


def test_event_occurred_at_is_timezone_aware():
    event = create_event(
        NotificationSent,
        notification_id=uuid4(),
        user_id=uuid4(),
    )

    assert event.occurred_at.tzinfo is not None
    assert event.occurred_at.utcoffset() is not None
