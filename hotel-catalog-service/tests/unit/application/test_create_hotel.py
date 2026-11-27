from unittest.mock import Mock

from app.application.use_cases.create_hotel import CreateHotel
from app.domain.entities.hotel import Hotel


def test_create_hotel_creates_and_saves_hotel():
    repository = Mock()

    use_case = CreateHotel(repository)

    hotel = use_case.execute(
        name="Grand Hotel",
        description="Luxury hotel",
        address="Main Street 1",
        city="Berlin",
        country="Germany",
        star_rating=5,
    )

    assert isinstance(hotel, Hotel)
    assert hotel.name == "Grand Hotel"
    assert hotel.description == "Luxury hotel"
    assert hotel.address == "Main Street 1"
    assert hotel.city == "Berlin"
    assert hotel.country == "Germany"
    assert hotel.star_rating == 5

    repository.add.assert_called_once_with(hotel)