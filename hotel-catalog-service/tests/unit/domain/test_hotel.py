from datetime import datetime, timezone

import pytest

from app.domain.entities.hotel import Hotel


def create_hotel(**kwargs) -> Hotel:
    data = {
        "name": "Test Hotel",
        "description": "Test description",
        "address": "Test address",
        "city": "Berlin",
        "country": "Germany",
        "star_rating": 4,
    }
    data.update(kwargs)

    return Hotel(**data)


def test_hotel_creation():
    hotel = create_hotel()

    assert hotel.name == "Test Hotel"
    assert hotel.description == "Test description"
    assert hotel.address == "Test address"
    assert hotel.city == "Berlin"
    assert hotel.country == "Germany"
    assert hotel.star_rating == 4
    assert hotel.is_active is True
    assert hotel.id is not None
    assert isinstance(hotel.created_at, datetime)
    assert isinstance(hotel.updated_at, datetime)


@pytest.mark.parametrize("star_rating", [0, -1, 6, 10])
def test_hotel_rejects_invalid_star_rating(star_rating):
    with pytest.raises(
        ValueError,
        match="Hotel star rating must be between 1 and 5",
    ):
        create_hotel(star_rating=star_rating)


def test_hotel_accepts_minimum_star_rating():
    hotel = create_hotel(star_rating=1)

    assert hotel.star_rating == 1


def test_hotel_accepts_maximum_star_rating():
    hotel = create_hotel(star_rating=5)

    assert hotel.star_rating == 5


def test_hotel_update():
    hotel = create_hotel(star_rating=3)

    old_updated_at = hotel.updated_at

    hotel.update(
        name="Updated Hotel",
        description="Updated description",
        address="New address",
        city="Munich",
        country="Germany",
        star_rating=5,
    )

    assert hotel.name == "Updated Hotel"
    assert hotel.description == "Updated description"
    assert hotel.address == "New address"
    assert hotel.city == "Munich"
    assert hotel.country == "Germany"
    assert hotel.star_rating == 5
    assert hotel.updated_at >= old_updated_at


def test_hotel_update_rejects_invalid_star_rating():
    hotel = create_hotel(star_rating=4)

    with pytest.raises(
        ValueError,
        match="Hotel star rating must be between 1 and 5",
    ):
        hotel.update(
            name="Updated Hotel",
            description="Updated description",
            address="New address",
            city="Munich",
            country="Germany",
            star_rating=6,
        )


def test_hotel_deactivate():
    hotel = create_hotel()

    hotel.deactivate()

    assert hotel.is_active is False


def test_hotel_activate():
    hotel = create_hotel()
    hotel.deactivate()

    hotel.activate()

    assert hotel.is_active is True