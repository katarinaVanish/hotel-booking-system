
import pytest
from uuid import uuid4

from app.application.use_cases.create_hotel import CreateHotel
from app.application.use_cases.get_hotel import GetHotel
from app.application.use_cases.get_hotels import GetHotels
from app.application.use_cases.update_hotel import UpdateHotel
from app.application.use_cases.delete_hotel import DeleteHotel


def test_create_hotel(cached_hotel_repository):
    use_case = CreateHotel(cached_hotel_repository)

    hotel = use_case.execute(
        name="Created Hotel",
        description="Created through use case",
        address="Main Street 1",
        city="Berlin",
        country="Germany",
        star_rating=4,
    )

    assert hotel.id is not None
    assert hotel.name == "Created Hotel"

    saved_hotel = cached_hotel_repository.get_by_id(hotel.id)

    assert saved_hotel is not None
    assert saved_hotel.name == "Created Hotel"


def test_get_hotel(cached_hotel_repository, hotel):
    cached_hotel_repository.add(hotel)

    use_case = GetHotel(cached_hotel_repository)

    result = use_case.execute(hotel.id)

    assert result.id == hotel.id
    assert result.name == hotel.name


def test_get_nonexistent_hotel(cached_hotel_repository):
    use_case = GetHotel(cached_hotel_repository)

    with pytest.raises(ValueError, match="Hotel not found"):
        use_case.execute(uuid4())


def test_get_hotels(cached_hotel_repository, hotel):
    cached_hotel_repository.add(hotel)

    second_hotel = cached_hotel_repository.repository

    from app.domain.entities.hotel import Hotel

    another_hotel = Hotel(
        name="Another Hotel",
        description="Second hotel",
        address="Second Street 2",
        city="Munich",
        country="Germany",
        star_rating=5,
    )

    second_hotel.add(another_hotel)

    use_case = GetHotels(cached_hotel_repository)

    result = use_case.execute()

    assert len(result) == 2
    assert {item.id for item in result} == {
        hotel.id,
        another_hotel.id,
    }


def test_update_hotel(cached_hotel_repository, hotel):
    cached_hotel_repository.add(hotel)

    use_case = UpdateHotel(cached_hotel_repository)

    result = use_case.execute(
        hotel_id=hotel.id,
        name="Updated Hotel",
        description="Updated description",
        address="New Street 5",
        city="Hamburg",
        country="Germany",
        star_rating=5,
    )

    assert result.name == "Updated Hotel"
    assert result.city == "Hamburg"
    assert result.star_rating == 5

    saved_hotel = cached_hotel_repository.get_by_id(hotel.id)

    assert saved_hotel is not None
    assert saved_hotel.name == "Updated Hotel"


def test_update_nonexistent_hotel(cached_hotel_repository):
    use_case = UpdateHotel(cached_hotel_repository)

    with pytest.raises(ValueError, match="Hotel not found"):
        use_case.execute(
            hotel_id=uuid4(),
            name="Updated Hotel",
            description="Updated description",
            address="New Street 5",
            city="Hamburg",
            country="Germany",
            star_rating=5,
        )


def test_delete_hotel(cached_hotel_repository, hotel):
    cached_hotel_repository.add(hotel)

    use_case = DeleteHotel(cached_hotel_repository)

    use_case.execute(hotel.id)

    assert cached_hotel_repository.get_by_id(hotel.id) is None


def test_delete_nonexistent_hotel(cached_hotel_repository):
    use_case = DeleteHotel(cached_hotel_repository)

    with pytest.raises(ValueError, match="Hotel not found"):
        use_case.execute(uuid4())
