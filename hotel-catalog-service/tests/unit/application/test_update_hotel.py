from unittest.mock import Mock

import pytest

from app.application.use_cases.update_hotel import UpdateHotel
from app.domain.entities.hotel import Hotel


def create_hotel() -> Hotel:
    return Hotel(
        name="Old Hotel",
        description="Old description",
        address="Old address",
        city="Berlin",
        country="Germany",
        star_rating=3,
    )


def test_update_hotel_updates_existing_hotel():
    hotel = create_hotel()

    repository = Mock()
    repository.get_by_id.return_value = hotel
    repository.update.return_value = True

    use_case = UpdateHotel(repository)

    result = use_case.execute(
        hotel_id=hotel.id,
        name="New Hotel",
        description="New description",
        address="New address",
        city="Munich",
        country="Germany",
        star_rating=5,
    )

    assert result is hotel
    assert hotel.name == "New Hotel"
    assert hotel.description == "New description"
    assert hotel.address == "New address"
    assert hotel.city == "Munich"
    assert hotel.country == "Germany"
    assert hotel.star_rating == 5

    repository.get_by_id.assert_called_once_with(hotel.id)
    repository.update.assert_called_once_with(hotel)


def test_update_hotel_raises_if_hotel_not_found():
    hotel_id = Mock()

    repository = Mock()
    repository.get_by_id.return_value = None

    use_case = UpdateHotel(repository)

    with pytest.raises(ValueError, match="Hotel not found"):
        use_case.execute(
            hotel_id=hotel_id,
            name="New Hotel",
            description="New description",
            address="New address",
            city="Munich",
            country="Germany",
            star_rating=5,
        )

    repository.get_by_id.assert_called_once_with(hotel_id)
    repository.update.assert_not_called()


def test_update_hotel_raises_if_repository_update_fails():
    hotel = create_hotel()

    repository = Mock()
    repository.get_by_id.return_value = hotel
    repository.update.return_value = False

    use_case = UpdateHotel(repository)

    with pytest.raises(ValueError, match="Hotel could not be updated"):
        use_case.execute(
            hotel_id=hotel.id,
            name="New Hotel",
            description="New description",
            address="New address",
            city="Munich",
            country="Germany",
            star_rating=5,
        )

    repository.get_by_id.assert_called_once_with(hotel.id)
    repository.update.assert_called_once_with(hotel)