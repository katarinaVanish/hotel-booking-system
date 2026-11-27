
from datetime import datetime, timezone
from uuid import uuid4

import pytest

from app.domain.entities.cancellation_info import CancellationInfo


def test_cancellation_info_creation():
    refund_id = uuid4()
    cancelled_at = datetime.now(timezone.utc)

    info = CancellationInfo(
        reason="Customer request",
        cancelled_at=cancelled_at,
        refund_id=refund_id,
    )

    assert info.reason == "Customer request"
    assert info.cancelled_at == cancelled_at
    assert info.refund_id == refund_id


def test_cancellation_info_without_refund():
    info = CancellationInfo(
        reason="Customer request",
        cancelled_at=datetime.now(timezone.utc),
    )

    assert info.refund_id is None


def test_cancellation_info_empty_reason():
    with pytest.raises(ValueError, match="Cancellation reason cannot be empty"):
        CancellationInfo(
            reason="   ",
            cancelled_at=datetime.now(timezone.utc),
        )


def test_cancellation_info_naive_datetime():
    with pytest.raises(ValueError, match="cancelled_at must be timezone-aware"):
        CancellationInfo(
            reason="Customer request",
            cancelled_at=datetime.now(),
        )


def test_cancellation_info_is_immutable():
    info = CancellationInfo(
        reason="Customer request",
        cancelled_at=datetime.now(timezone.utc),
    )

    with pytest.raises(AttributeError):
        info.reason = "Another reason"
