
from uuid import UUID

from app.application.use_cases.change_user_role import ChangeUserRole
from app.presentation.api.dependencies import (
    user_repository,
    event_publisher
)


def register_user(client, email):
    response = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": "StrongPassword123"
        }
    )

    assert response.status_code == 201

    return response.json()


def login_user(client, email):
    response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": "StrongPassword123"
        }
    )

    assert response.status_code == 200

    return response.json()["access_token"]


def create_admin(client, email):
    user = register_user(client, email)

    ChangeUserRole(
        user_repository,
        event_publisher
    ).execute(
        UUID(user["id"]),
        "ADMIN"
    )

    return user


def test_register_user_api(client):
    response = client.post(
        "/auth/register",
        json={
            "email": "api-register@example.com",
            "password": "StrongPassword123"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["email"] == "api-register@example.com"
    assert data["role"] == "CUSTOMER"
    assert data["is_blocked"] is False
    assert "password_hash" not in data


def test_register_duplicate_email_api(client):
    register_user(client, "api-duplicate@example.com")

    response = client.post(
        "/auth/register",
        json={
            "email": "api-duplicate@example.com",
            "password": "AnotherPassword123"
        }
    )

    assert response.status_code == 409


def test_register_invalid_data_api(client):
    response = client.post(
        "/auth/register",
        json={
            "email": "invalid-email",
            "password": "123"
        }
    )

    assert response.status_code == 422


def test_login_success_api(client):
    register_user(client, "api-login@example.com")

    response = client.post(
        "/auth/login",
        json={
            "email": "api-login@example.com",
            "password": "StrongPassword123"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["token_type"] == "bearer"
    assert data["access_token"]


def test_login_wrong_password_api(client):
    register_user(client, "api-wrong-password@example.com")

    response = client.post(
        "/auth/login",
        json={
            "email": "api-wrong-password@example.com",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401


def test_get_current_user_api(client):
    register_user(client, "api-me@example.com")

    token = login_user(
        client,
        "api-me@example.com"
    )

    response = client.get(
        "/auth/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert response.json()["email"] == "api-me@example.com"


def test_get_current_user_invalid_token_api(client):
    response = client.get(
        "/auth/me",
        headers={
            "Authorization": "Bearer invalid-token"
        }
    )

    assert response.status_code == 401


def test_customer_cannot_access_admin_endpoint(client):
    user = register_user(
        client,
        "api-customer@example.com"
    )

    token = login_user(
        client,
        "api-customer@example.com"
    )

    response = client.get(
        f"/users/{user['id']}",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 403


def test_admin_can_manage_user_api(client):
    # Создаём обычного пользователя.
    target = register_user(
        client,
        "api-target@example.com"
    )

    # Создаём администратора.
    create_admin(
        client,
        "api-admin@example.com"
    )

    admin_token = login_user(
        client,
        "api-admin@example.com"
    )

    headers = {
        "Authorization": f"Bearer {admin_token}"
    }

    # Администратор получает пользователя.
    response = client.get(
        f"/users/{target['id']}",
        headers=headers
    )

    assert response.status_code == 200

    # Изменяем роль пользователя.
    response = client.put(
        f"/users/{target['id']}/role",
        json={
            "role": "HOTEL_MANAGER"
        },
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["role"] == "HOTEL_MANAGER"

    # Блокируем пользователя.
    response = client.post(
        f"/users/{target['id']}/block",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["is_blocked"] is True

    # Заблокированный пользователь не может войти.
    response = client.post(
        "/auth/login",
        json={
            "email": "api-target@example.com",
            "password": "StrongPassword123"
        }
    )

    assert response.status_code == 401

    # Разблокируем пользователя.
    response = client.post(
        f"/users/{target['id']}/unblock",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["is_blocked"] is False

    # После разблокировки пользователь может войти.
    response = client.post(
        "/auth/login",
        json={
            "email": "api-target@example.com",
            "password": "StrongPassword123"
        }
    )

    assert response.status_code == 200


def test_admin_get_nonexistent_user_api(client):
    create_admin(
        client,
        "api-admin-notfound@example.com"
    )

    token = login_user(
        client,
        "api-admin-notfound@example.com"
    )

    from uuid import uuid4

    response = client.get(
        f"/users/{uuid4()}",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 404
