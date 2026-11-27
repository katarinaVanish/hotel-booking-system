from unittest.mock import Mock

from app.application.use_cases.get_hotels import GetHotels
from app.domain.entities.hotel import Hotel


def create_hotel(name: str) -> Hotel:
    return Hotel(
        name=name,
        description="Description",
        address="Address",
        city="Berlin",
        country="Germany",
        star_rating=4,
    )


def test_get_hotels_returns_all_hotels():
    hotel1 = create_hotel("Hotel One")
    hotel2 = create_hotel("Hotel Two")

    repository = Mock()
    repository.get_all.return_value = [hotel1, hotel2]

    use_case = GetHotels(repository)

    result = use_case.execute()

    assert result == [hotel1, hotel2]
    repository.get_all.assert_called_once()


def test_get_hotels_returns_empty_list():
    repository = Mock()
    repository.get_all.return_value = []

    use_case = GetHotels(repository)

    result = use_case.execute()

    assert result == []
    repository.get_all.assert_called_once()