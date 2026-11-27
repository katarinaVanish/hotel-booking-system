from datetime import date, datetime, timedelta

import pytest

from app.domain.value_objects.stay_period import StayPeriod


def test_stay_period_creation():
    check_in = date.today() + timedelta(days=5)
    check_out = check_in + timedelta(days=3)

    period = StayPeriod(check_in, check_out)

    assert period.check_in == check_in
    assert period.check_out == check_out
    assert period.nights == 3


def test_stay_period_one_night():
    check_in = date.today() + timedelta(days=5)
    check_out = check_in + timedelta(days=1)

    period = StayPeriod(check_in, check_out)

    assert period.nights == 1


def test_stay_period_rejects_equal_dates():
    day = date.today() + timedelta(days=5)

    with pytest.raises(ValueError):
        StayPeriod(day, day)


def test_stay_period_rejects_reversed_dates():
    check_in = date.today() + timedelta(days=10)
    check_out = date.today() + timedelta(days=5)

    with pytest.raises(ValueError):
        StayPeriod(check_in, check_out)


def test_stay_period_rejects_past_check_in():
    yesterday = date.today() - timedelta(days=1)
    tomorrow = date.today() + timedelta(days=1)

    with pytest.raises(
        ValueError,
        match="check_in cannot be in the past",
    ):
        StayPeriod(yesterday, tomorrow)


def test_stay_period_rejects_datetime():
    check_in = datetime.now() + timedelta(days=5)
    check_out = datetime.now() + timedelta(days=7)

    with pytest.raises(ValueError, match="check_in must be a date"):
        StayPeriod(check_in, check_out)


def test_stay_period_is_immutable():
    period = StayPeriod(
        date.today() + timedelta(days=5),
        date.today() + timedelta(days=7),
    )

    with pytest.raises(AttributeError):
        period.check_in = date.today()