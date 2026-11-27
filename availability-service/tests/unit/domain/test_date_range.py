from datetime import date, datetime

import pytest

from app.domain.value_objects.date_range import DateRange


def test_date_range_creation():
    date_range = DateRange(
        start_date=date(2026, 11, 22),
        end_date=date(2026, 11, 25),
    )

    assert date_range.start_date == date(2026, 11, 22)
    assert date_range.end_date == date(2026, 11, 25)


def test_date_range_rejects_equal_dates():
    with pytest.raises(
        ValueError,
        match="start_date must be earlier than end_date",
    ):
        DateRange(
            start_date=date(2026, 11, 22),
            end_date=date(2026, 11, 22),
        )


def test_date_range_rejects_reversed_dates():
    with pytest.raises(
        ValueError,
        match="start_date must be earlier than end_date",
    ):
        DateRange(
            start_date=date(2026, 11, 25),
            end_date=date(2026, 11, 22),
        )


def test_date_range_rejects_datetime_as_start_date():
    with pytest.raises(ValueError, match="start_date must be a date"):
        DateRange(
            start_date=datetime(2026, 11, 22),
            end_date=date(2026, 11, 25),
        )


def test_date_range_rejects_datetime_as_end_date():
    with pytest.raises(ValueError, match="end_date must be a date"):
        DateRange(
            start_date=date(2026, 11, 22),
            end_date=datetime(2026, 11, 25),
        )


def test_date_range_overlaps():
    first = DateRange(
        date(2026, 11, 22),
        date(2026, 11, 25),
    )
    second = DateRange(
        date(2026, 11, 24),
        date(2026, 11, 27),
    )

    assert first.overlaps(second) is True


def test_date_range_does_not_overlap():
    first = DateRange(
        date(2026, 11, 22),
        date(2026, 11, 25),
    )
    second = DateRange(
        date(2026, 11, 25),
        date(2026, 11, 28),
    )

    assert first.overlaps(second) is False


def test_date_range_contains_date():
    date_range = DateRange(
        date(2026, 11, 22),
        date(2026, 11, 25),
    )

    assert date_range.contains(date(2026, 11, 22)) is True
    assert date_range.contains(date(2026, 11, 24)) is True


def test_date_range_does_not_contain_end_date():
    date_range = DateRange(
        date(2026, 11, 22),
        date(2026, 11, 25),
    )

    assert date_range.contains(date(2026, 11, 25)) is False


def test_date_range_is_immutable():
    date_range = DateRange(
        date(2026, 11, 22),
        date(2026, 11, 25),
    )

    with pytest.raises(AttributeError):
        date_range.start_date = date(2026, 11, 23)