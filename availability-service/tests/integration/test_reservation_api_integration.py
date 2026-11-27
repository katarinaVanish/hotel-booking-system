from uuid import uuid4


def test_create_reservation(
    client,
):
    room_id = str(uuid4())

    response = client.post(
        "/reservations",
        json={
            "room_id": room_id,
            "start_date": "2026-12-01",
            "end_date": "2026-12-05",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["reservation_id"] is not None
    assert data["room_id"] == room_id
    assert data["start_date"] == "2026-12-01"
    assert data["end_date"] == "2026-12-05"
    assert data["status"] == "RESERVED"


def test_get_reservation(
    client,
):
    room_id = str(uuid4())

    create_response = client.post(
        "/reservations",
        json={
            "room_id": room_id,
            "start_date": "2026-12-10",
            "end_date": "2026-12-15",
        },
    )

    assert create_response.status_code == 201

    reservation_id = create_response.json()["reservation_id"]

    response = client.get(
        f"/reservations/{reservation_id}"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["reservation_id"] == reservation_id
    assert data["room_id"] == room_id
    assert data["status"] == "RESERVED"


def test_get_missing_reservation(
    client,
):
    reservation_id = str(uuid4())

    response = client.get(
        f"/reservations/{reservation_id}"
    )

    assert response.status_code == 404


def test_confirm_reservation(
    client,
):
    room_id = str(uuid4())

    create_response = client.post(
        "/reservations",
        json={
            "room_id": room_id,
            "start_date": "2026-12-20",
            "end_date": "2026-12-25",
        },
    )

    assert create_response.status_code == 201

    reservation_id = create_response.json()["reservation_id"]

    response = client.post(
        f"/reservations/{reservation_id}/confirm"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["reservation_id"] == reservation_id
    assert data["status"] == "CONFIRMED"


def test_release_reservation(
    client,
):
    room_id = str(uuid4())

    create_response = client.post(
        "/reservations",
        json={
            "room_id": room_id,
            "start_date": "2026-12-20",
            "end_date": "2026-12-25",
        },
    )

    assert create_response.status_code == 201

    reservation_id = create_response.json()["reservation_id"]

    response = client.post(
        f"/reservations/{reservation_id}/release"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["reservation_id"] == reservation_id
    assert data["status"] == "RELEASED"


def test_create_overlapping_reservation_returns_conflict(
    client,
):
    room_id = str(uuid4())

    first_response = client.post(
        "/reservations",
        json={
            "room_id": room_id,
            "start_date": "2026-12-01",
            "end_date": "2026-12-05",
        },
    )

    assert first_response.status_code == 201

    second_response = client.post(
        "/reservations",
        json={
            "room_id": room_id,
            "start_date": "2026-12-03",
            "end_date": "2026-12-07",
        },
    )

    assert second_response.status_code == 409



def test_create_reservation_with_invalid_dates_returns_422(
    client,
):
    response = client.post(
        "/reservations",
        json={
            "room_id": str(uuid4()),
            "start_date": "2026-12-10",
            "end_date": "2026-12-05",
        },
    )

    assert response.status_code == 422


def test_create_reservation_without_room_id_returns_422(
    client,
):
    response = client.post(
        "/reservations",
        json={
            "start_date": "2026-12-10",
            "end_date": "2026-12-15",
        },
    )

    assert response.status_code == 422