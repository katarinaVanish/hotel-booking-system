
from uuid import uuid4

from app.domain.entities.hotel import Hotel


def test_add_hotel(hotel_repository, hotel):
    hotel_repository.add(hotel)

    result = hotel_repository.get_by_id(hotel.id)

    assert result is not None
    assert result.id == hotel.id
    assert result.name == hotel.name
    assert result.city == hotel.city
    assert result.star_rating == hotel.star_rating


def test_get_all_hotels(hotel_repository, hotel):
    hotel_repository.add(hotel)

    second_hotel = Hotel(
        name="Second Hotel",
        description="Another test hotel",
        address="Second Street 20",
        city="Munich",
        country="Germany",
        star_rating=5,
    )

    hotel_repository.add(second_hotel)

    result = hotel_repository.get_all()

    assert len(result) == 2
    assert {item.id for item in result} == {
        hotel.id,
        second_hotel.id,
    }


def test_get_hotel_by_id(hotel_repository, hotel):
    hotel_repository.add(hotel)

    result = hotel_repository.get_by_id(hotel.id)

    assert result is not None
    assert result.id == hotel.id
    assert result.name == "Test Hotel"


def test_get_nonexistent_hotel(hotel_repository):
    result = hotel_repository.get_by_id(uuid4())

    assert result is None


def test_update_hotel(hotel_repository, hotel):
    hotel_repository.add(hotel)

    hotel.name = "Updated Hotel"
    hotel.city = "Hamburg"
    hotel.star_rating = 5

    result = hotel_repository.update(hotel)

    assert result is True

    updated_hotel = hotel_repository.get_by_id(hotel.id)

    assert updated_hotel is not None
    assert updated_hotel.name == "Updated Hotel"
    assert updated_hotel.city == "Hamburg"
    assert updated_hotel.star_rating == 5


def test_update_nonexistent_hotel(hotel_repository, hotel):
    result = hotel_repository.update(hotel)

    assert result is False


def test_delete_hotel(hotel_repository, hotel):
    hotel_repository.add(hotel)

    result = hotel_repository.delete(hotel.id)

    assert result is True
    assert hotel_repository.get_by_id(hotel.id) is None


def test_delete_nonexistent_hotel(hotel_repository):
    result = hotel_repository.delete(uuid4())

    assert result is False
