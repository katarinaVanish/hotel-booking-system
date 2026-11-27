import pytest

from app.domain.entities.hotel import Hotel
from app.infrastructure.persistence.in_memory_hotel_repository import (
    InMemoryHotelRepository,
)


def create_hotel(name: str = "Test Hotel") -> Hotel:
    return Hotel(
        name=name,
        description="Description",
        address="Address",
        city="Berlin",
        country="Germany",
        star_rating=4,
    )


def test_add_hotel():
    repository = InMemoryHotelRepository()
    hotel = create_hotel()

    repository.add(hotel)

    assert repository.get_by_id(hotel.id) is hotel


def test_add_hotel_with_duplicate_id_raises_error():
    repository = InMemoryHotelRepository()

    hotel = create_hotel()

    repository.add(hotel)

    with pytest.raises(
        ValueError,
        match="Hotel with this ID already exists",
    ):
        repository.add(hotel)


def test_get_by_id_returns_hotel():
    repository = InMemoryHotelRepository()
    hotel = create_hotel()

    repository.add(hotel)

    result = repository.get_by_id(hotel.id)

    assert result is hotel


def test_get_by_id_returns_none_for_missing_hotel():
    repository = InMemoryHotelRepository()

    hotel = create_hotel()

    result = repository.get_by_id(hotel.id)

    assert result is None


def test_get_all_returns_all_hotels():
    repository = InMemoryHotelRepository()

    hotel1 = create_hotel("Hotel One")
    hotel2 = create_hotel("Hotel Two")

    repository.add(hotel1)
    repository.add(hotel2)

    result = repository.get_all()

    assert len(result) == 2
    assert hotel1 in result
    assert hotel2 in result


def test_get_all_returns_empty_list_for_empty_repository():
    repository = InMemoryHotelRepository()

    result = repository.get_all()

    assert result == []


def test_update_hotel():
    repository = InMemoryHotelRepository()

    hotel = create_hotel()
    repository.add(hotel)

    hotel.name = "Updated Hotel"

    result = repository.update(hotel)

    assert result is True
    assert repository.get_by_id(hotel.id) is hotel
    assert repository.get_by_id(hotel.id).name == "Updated Hotel"


def test_update_missing_hotel_returns_false():
    repository = InMemoryHotelRepository()

    hotel = create_hotel()

    result = repository.update(hotel)

    assert result is False


def test_delete_hotel():
    repository = InMemoryHotelRepository()

    hotel = create_hotel()
    repository.add(hotel)

    result = repository.delete(hotel.id)

    assert result is True
    assert repository.get_by_id(hotel.id) is None


def test_delete_missing_hotel_returns_false():
    repository = InMemoryHotelRepository()

    hotel = create_hotel()

    result = repository.delete(hotel.id)

    assert result is False