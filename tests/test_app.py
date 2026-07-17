from unittest.mock import MagicMock, patch

from mysql.connector import Error

import app as application


def create_mock_connection():
    connection = MagicMock()
    cursor = MagicMock()

    connection.cursor.return_value = cursor
    connection.is_connected.return_value = True

    return connection, cursor


def test_health_endpoint_returns_healthy():
    connection, cursor = create_mock_connection()
    cursor.fetchone.return_value = (1,)

    with patch(
        "app.get_db_connection",
        return_value=connection,
    ):
        client = application.app.test_client()
        response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {
        "status": "healthy",
        "application": "running",
        "database": "connected",
    }

    cursor.execute.assert_called_once_with("SELECT 1")


def test_health_endpoint_returns_unhealthy_when_database_fails():
    with patch(
        "app.get_db_connection",
        side_effect=Error("Database unavailable"),
    ):
        client = application.app.test_client()
        response = client.get("/health")

    assert response.status_code == 503
    assert response.get_json() == {
        "status": "unhealthy",
        "application": "running",
        "database": "disconnected",
    }


def test_empty_message_is_rejected():
    client = application.app.test_client()

    response = client.post(
        "/messages",
        data={"message": "   "},
    )

    assert response.status_code == 400
    assert response.get_json() == {
        "error": "Message cannot be empty."
    }


def test_message_longer_than_255_characters_is_rejected():
    client = application.app.test_client()

    response = client.post(
        "/messages",
        data={"message": "a" * 256},
    )

    assert response.status_code == 400
    assert response.get_json() == {
        "error": "Message cannot exceed 255 characters."
    }


def test_valid_message_is_saved():
    connection, cursor = create_mock_connection()
    cursor.lastrowid = 1

    with patch(
        "app.get_db_connection",
        return_value=connection,
    ):
        client = application.app.test_client()

        response = client.post(
            "/messages",
            data={"message": "Automated pipeline test"},
        )

    assert response.status_code == 201
    assert response.get_json() == {
        "id": 1,
        "message": "Automated pipeline test",
    }

    cursor.execute.assert_called_once_with(
        "INSERT INTO messages (message) VALUES (%s)",
        ("Automated pipeline test",),
    )
    connection.commit.assert_called_once()


def test_home_page_displays_stored_messages():
    connection, cursor = create_mock_connection()

    cursor.fetchall.return_value = [
        {
            "id": 1,
            "message": "Stored database message",
            "created_at": "2026-07-18 00:00:00",
        }
    ]

    with patch(
        "app.get_db_connection",
        return_value=connection,
    ):
        client = application.app.test_client()
        response = client.get("/")

    assert response.status_code == 200
    assert b"Stored database message" in response.data
