from unittest.mock import Mock

import pytest

from app.application.use_cases.get_hotel import GetHotel
from app.domain.entities.hotel import Hotel


def create_hotel() -> Hotel:
    return Hotel(
        name="Test Hotel",
        description="Test description",
        address="Test address",
        city="Berlin",
        country="Germany",
        star_rating=4,
    )


def test_get_hotel_returns_hotel():
    hotel = create_hotel()

    repository = Mock()
    repository.get_by_id.return_value = hotel

    use_case = GetHotel(repository)

    result = use_case.execute(hotel.id)

    assert result is hotel
    repository.get_by_id.assert_called_once_with(hotel.id)


def test_get_hotel_raises_if_hotel_not_found():
    hotel_id = Mock()

    repository = Mock()
    repository.get_by_id.return_value = None

    use_case = GetHotel(repository)

    with pytest.raises(ValueError, match="Hotel not found"):
        use_case.execute(hotel_id)

    repository.get_by_id.assert_called_once_with(hotel_id)