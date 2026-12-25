"""API tests for simulation session management."""

from collections.abc import Iterator
from datetime import datetime, timedelta
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from backend.api.main import app
from backend.api.routes.sessions import get_session_manager
from backend.services.session_manager import SessionManager


@pytest.fixture
def client() -> Iterator[TestClient]:
    """Give each test an isolated in-memory session manager."""
    manager = SessionManager()
    app.dependency_overrides[get_session_manager] = lambda: manager
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_session_manager, None)


def create_session(client: TestClient) -> dict[str, object]:
    response = client.post(
        "/api/v1/sessions",
        json={"environment_name": "test-world"},
    )
    assert response.status_code == 201
    return response.json()


def assert_utc_timestamp(value: str | None) -> None:
    assert value is not None
    timestamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    assert timestamp.utcoffset() == timedelta(0)


def test_create_session(client: TestClient) -> None:
    response = client.post("/api/v1/sessions", json={})

    assert response.status_code == 201
    session = response.json()
    assert session["status"] == "CREATED"
    assert session["environment_name"] is None
    assert session["started_at"] is None
    assert session["stopped_at"] is None
    assert session["session_id"]
    assert_utc_timestamp(session["created_at"])


def test_retrieve_session(client: TestClient) -> None:
    created = create_session(client)

    response = client.get(f"/api/v1/sessions/{created['session_id']}")

    assert response.status_code == 200
    assert response.json()["session_id"] == created["session_id"]
    assert response.json()["environment_name"] == "test-world"


def test_list_sessions(client: TestClient) -> None:
    first = create_session(client)
    second = create_session(client)

    response = client.get("/api/v1/sessions")

    assert response.status_code == 200
    assert [item["session_id"] for item in response.json()["sessions"]] == [
        first["session_id"],
        second["session_id"],
    ]


def test_start_created_session(client: TestClient) -> None:
    created = create_session(client)

    response = client.post(f"/api/v1/sessions/{created['session_id']}/start")

    assert response.status_code == 200
    assert response.json()["status"] == "RUNNING"
    assert_utc_timestamp(response.json()["started_at"])


def test_stop_running_session(client: TestClient) -> None:
    created = create_session(client)
    client.post(f"/api/v1/sessions/{created['session_id']}/start")

    response = client.post(f"/api/v1/sessions/{created['session_id']}/stop")

    assert response.status_code == 200
    assert response.json()["status"] == "STOPPED"
    assert_utc_timestamp(response.json()["stopped_at"])


def test_stop_created_session(client: TestClient) -> None:
    created = create_session(client)

    response = client.post(f"/api/v1/sessions/{created['session_id']}/stop")

    assert response.status_code == 200
    assert response.json()["status"] == "STOPPED"
    assert response.json()["started_at"] is None
    assert_utc_timestamp(response.json()["stopped_at"])


def test_restarting_stopped_session_returns_conflict(client: TestClient) -> None:
    created = create_session(client)
    client.post(f"/api/v1/sessions/{created['session_id']}/stop")

    response = client.post(f"/api/v1/sessions/{created['session_id']}/start")

    assert response.status_code == 409


def test_deleting_running_session_returns_conflict(client: TestClient) -> None:
    created = create_session(client)
    client.post(f"/api/v1/sessions/{created['session_id']}/start")

    response = client.delete(f"/api/v1/sessions/{created['session_id']}")

    assert response.status_code == 409


def test_delete_stopped_session(client: TestClient) -> None:
    created = create_session(client)
    client.post(f"/api/v1/sessions/{created['session_id']}/stop")

    response = client.delete(f"/api/v1/sessions/{created['session_id']}")

    assert response.status_code == 204
    assert client.get(f"/api/v1/sessions/{created['session_id']}").status_code == 404


@pytest.mark.parametrize(
    ("method", "suffix"),
    [
        ("GET", ""),
        ("POST", "/start"),
        ("POST", "/stop"),
        ("DELETE", ""),
    ],
)
def test_unknown_session_returns_not_found(
    client: TestClient, method: str, suffix: str
) -> None:
    response = client.request(method, f"/api/v1/sessions/{uuid4()}{suffix}")

    assert response.status_code == 404


def test_invalid_session_creation_is_rejected(client: TestClient) -> None:
    response = client.post("/api/v1/sessions", json={"environment_name": " "})

    assert response.status_code == 422
