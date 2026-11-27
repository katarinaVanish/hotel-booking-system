
from uuid import uuid4


def get_hotel_payload():
    return {
        "name": "API Test Hotel",
        "description": "Hotel created through API",
        "address": "API Street 10",
        "city": "Berlin",
        "country": "Germany",
        "star_rating": 4,
    }


def test_create_hotel_api(client):
    response = client.post(
        "/hotels",
        json=get_hotel_payload(),
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "API Test Hotel"
    assert data["city"] == "Berlin"
    assert data["star_rating"] == 4
    assert data["is_active"] is True
    assert "id" in data
    assert "created_at" in data


def test_get_hotels_api(client):
    client.post(
        "/hotels",
        json=get_hotel_payload(),
    )

    response = client.get("/hotels")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["name"] == "API Test Hotel"


def test_get_hotel_by_id_api(client):
    create_response = client.post(
        "/hotels",
        json=get_hotel_payload(),
    )

    hotel_id = create_response.json()["id"]

    response = client.get(f"/hotels/{hotel_id}")

    assert response.status_code == 200
    assert response.json()["id"] == hotel_id
    assert response.json()["name"] == "API Test Hotel"


def test_get_nonexistent_hotel_api(client):
    hotel_id = str(uuid4())

    response = client.get(f"/hotels/{hotel_id}")

    assert response.status_code == 404
    assert response.json()["detail"] == "Hotel not found"


def test_update_hotel_api(client):
    create_response = client.post(
        "/hotels",
        json=get_hotel_payload(),
    )

    hotel_id = create_response.json()["id"]

    updated_payload = {
        "name": "Updated API Hotel",
        "description": "Updated description",
        "address": "New Street 20",
        "city": "Hamburg",
        "country": "Germany",
        "star_rating": 5,
    }

    response = client.put(
        f"/hotels/{hotel_id}",
        json=updated_payload,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["name"] == "Updated API Hotel"
    assert data["city"] == "Hamburg"
    assert data["star_rating"] == 5


def test_update_nonexistent_hotel_api(client):
    response = client.put(
        f"/hotels/{uuid4()}",
        json=get_hotel_payload(),
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Hotel not found"


def test_delete_hotel_api(client):
    create_response = client.post(
        "/hotels",
        json=get_hotel_payload(),
    )

    hotel_id = create_response.json()["id"]

    response = client.delete(f"/hotels/{hotel_id}")

    assert response.status_code == 204

    get_response = client.get(f"/hotels/{hotel_id}")

    assert get_response.status_code == 404


def test_delete_nonexistent_hotel_api(client):
    response = client.delete(f"/hotels/{uuid4()}")

    assert response.status_code == 404


def test_create_hotel_invalid_rating_api(client):
    payload = get_hotel_payload()
    payload["star_rating"] = 6

    response = client.post(
        "/hotels",
        json=payload,
    )

    assert response.status_code == 422


def test_create_hotel_empty_name_api(client):
    payload = get_hotel_payload()
    payload["name"] = ""

    response = client.post(
        "/hotels",
        json=payload,
    )

    assert response.status_code == 422


def test_create_hotel_missing_field_api(client):
    payload = get_hotel_payload()
    del payload["city"]

    response = client.post(
        "/hotels",
        json=payload,
    )

    assert response.status_code == 422
