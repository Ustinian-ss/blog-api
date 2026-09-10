"""Tests for authentication endpoints."""

from fastapi import status


def test_register_user(client):
    """Test user registration."""
    response = client.post("/api/v1/auth/register", json={
        "username": "newuser",
        "email": "newuser@example.com",
        "password": "newpass123",
        "display_name": "New User",
    })
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["username"] == "newuser"
    assert data["email"] == "newuser@example.com"
    assert "password" not in data


def test_register_duplicate_user(client, test_user):
    """Test registration with duplicate username."""
    response = client.post("/api/v1/auth/register", json={
        "username": "testuser",
        "email": "another@example.com",
        "password": "testpass123",
    })
    assert response.status_code == status.HTTP_409_CONFLICT


def test_login(client, test_user):
    """Test user login."""
    response = client.post("/api/v1/auth/login", json={
        "username": "testuser",
        "password": "testpass123",
    })
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["user"]["username"] == "testuser"


def test_login_invalid_credentials(client):
    """Test login with wrong password."""
    response = client.post("/api/v1/auth/login", json={
        "username": "testuser",
        "password": "wrongpassword",
    })
    assert response.status_code == status.HTTP_401_UNAUTHORIZED