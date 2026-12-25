"""API tests for simulation action ingestion."""

from collections.abc import Iterator
from datetime import datetime, timedelta
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from httpx import Response

from backend.api.main import app
from backend.api.routes.actions import get_action_manager
from backend.api.routes.sessions import get_session_manager
from backend.services.action_manager import ActionManager
from backend.services.session_manager import SessionManager


@pytest.fixture
def client() -> Iterator[TestClient]:
    """Give each test isolated in-memory session and action managers."""
    session_manager = SessionManager()
    action_manager = ActionManager()
    app.dependency_overrides[get_session_manager] = lambda: session_manager
    app.dependency_overrides[get_action_manager] = lambda: action_manager
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_session_manager, None)
        app.dependency_overrides.pop(get_action_manager, None)


def create_session(client: TestClient) -> dict[str, object]:
    """Create a session and return its response data."""
    response = client.post(
        "/api/v1/sessions",
        json={"environment_name": "test-world"},
    )
    assert response.status_code == 201, response.text
    return response.json()


def start_session(client: TestClient, session_id: str) -> None:
    """Start a session and verify that the transition succeeded."""
    response = client.post(f"/api/v1/sessions/{session_id}/start")
    assert response.status_code == 200, response.text


def submit_action(
    client: TestClient,
    session_id: str,
    payload: dict[str, object],
    expected_status: int = 202,
) -> Response:
    """Submit an action and verify the expected HTTP status."""
    response = client.post(
        f"/api/v1/sessions/{session_id}/actions",
        json=payload,
    )
    assert response.status_code == expected_status, response.text
    return response


def assert_utc_timestamp(value: str | None) -> None:
    """Assert that a timestamp is present and represents UTC."""
    assert value is not None
    timestamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    assert timestamp.tzinfo is not None
    assert timestamp.utcoffset() == timedelta(0)


def test_submit_valid_discrete_action(client: TestClient) -> None:
    """Accept a discrete action for a running session."""
    session_id = str(create_session(client)["session_id"])
    start_session(client, session_id)

    response = submit_action(
        client,
        session_id,
        {"action_type": "MOVE_FORWARD"},
    )

    action = response.json()
    assert action["session_id"] == session_id
    assert action["action_type"] == "MOVE_FORWARD"
    assert action["status"] == "ACCEPTED"
    assert UUID(action["request_id"])
    assert_utc_timestamp(action["accepted_at"])


def test_submit_valid_vector_action(client: TestClient) -> None:
    """Accept a movement action with a non-zero vector."""
    session_id = str(create_session(client)["session_id"])
    start_session(client, session_id)

    response = submit_action(
        client,
        session_id,
        {
            "action_type": "MOVE_VECTOR",
            "vector": {"x": 0.5, "y": 0.0, "z": -0.5},
        },
    )

    assert response.json()["vector"] == {"x": 0.5, "y": 0.0, "z": -0.5}


@pytest.mark.parametrize(
    "payload",
    [
        pytest.param({"action_type": "MOVE_VECTOR"}, id="missing-vector"),
        pytest.param(
            {
                "action_type": "MOVE_VECTOR",
                "vector": {"x": 0.0, "y": 0.0, "z": 0.0},
            },
            id="zero-vector",
        ),
        pytest.param(
            {
                "action_type": "MOVE_VECTOR",
                "vector": {"x": 1.1, "y": 0.0, "z": 0.0},
            },
            id="coordinate-out-of-range",
        ),
        pytest.param(
            {
                "action_type": "MOVE_FORWARD",
                "vector": {"x": 0.5, "y": 0.0, "z": 0.0},
            },
            id="vector-on-discrete-action",
        ),
        pytest.param({"action_type": "FLY"}, id="unknown-action-type"),
    ],
)
def test_invalid_action_requests_return_unprocessable_entity(
    client: TestClient,
    payload: dict[str, object],
) -> None:
    """Reject action requests that fail schema validation."""
    session_id = str(create_session(client)["session_id"])
    start_session(client, session_id)

    submit_action(client, session_id, payload, expected_status=422)


def test_submit_action_for_unknown_session_returns_not_found(
    client: TestClient,
) -> None:
    """Return 404 when submitting to an unknown session."""
    submit_action(
        client,
        str(uuid4()),
        {"action_type": "MOVE_FORWARD"},
        expected_status=404,
    )


def test_submit_action_to_created_session_returns_conflict(
    client: TestClient,
) -> None:
    """Reject action submission before a session is started."""
    session_id = str(create_session(client)["session_id"])

    submit_action(
        client,
        session_id,
        {"action_type": "MOVE_FORWARD"},
        expected_status=409,
    )


def test_submit_action_to_stopped_session_returns_conflict(
    client: TestClient,
) -> None:
    """Reject action submission after a session has stopped."""
    session_id = str(create_session(client)["session_id"])
    start_session(client, session_id)
    stop_response = client.post(f"/api/v1/sessions/{session_id}/stop")
    assert stop_response.status_code == 200, stop_response.text

    submit_action(
        client,
        session_id,
        {"action_type": "MOVE_FORWARD"},
        expected_status=409,
    )


def test_full_action_queue_returns_too_many_requests(
    client: TestClient,
) -> None:
    """Return 429 instead of discarding actions when the queue is full."""
    action_manager = ActionManager(capacity=2)
    app.dependency_overrides[get_action_manager] = lambda: action_manager

    session_id = str(create_session(client)["session_id"])
    start_session(client, session_id)
    payload = {"action_type": "MOVE_FORWARD"}
    submit_action(client, session_id, payload)
    submit_action(client, session_id, payload)

    response = submit_action(
        client,
        session_id,
        payload,
        expected_status=429,
    )

    assert "queue" in response.json()["detail"].lower()
    assert "full" in response.json()["detail"].lower()


def test_pending_actions_are_returned_in_fifo_order(client: TestClient) -> None:
    """List queued actions in the order they were submitted."""
    session_id = str(create_session(client)["session_id"])
    start_session(client, session_id)

    for action_type in ("MOVE_FORWARD", "TURN_LEFT", "TURN_RIGHT"):
        submit_action(client, session_id, {"action_type": action_type})

    response = client.get(f"/api/v1/sessions/{session_id}/actions")

    assert response.status_code == 200, response.text
    assert [action["action_type"] for action in response.json()["actions"]] == [
        "MOVE_FORWARD",
        "TURN_LEFT",
        "TURN_RIGHT",
    ]


def test_get_pending_actions_does_not_remove_actions(
    client: TestClient,
) -> None:
    """Return the same pending action on repeated queue snapshots."""
    session_id = str(create_session(client)["session_id"])
    start_session(client, session_id)
    submitted = submit_action(
        client,
        session_id,
        {"action_type": "MOVE_FORWARD"},
    ).json()

    first_response = client.get(f"/api/v1/sessions/{session_id}/actions")
    second_response = client.get(f"/api/v1/sessions/{session_id}/actions")

    assert first_response.status_code == 200, first_response.text
    assert second_response.status_code == 200, second_response.text
    first_actions = first_response.json()["actions"]
    second_actions = second_response.json()["actions"]
    assert len(first_actions) == len(second_actions) == 1
    assert first_actions[0]["request_id"] == submitted["request_id"]
    assert second_actions[0]["request_id"] == submitted["request_id"]


def test_get_pending_actions_for_stopped_session(client: TestClient) -> None:
    """Allow reading pending actions after the session stops."""
    session_id = str(create_session(client)["session_id"])
    start_session(client, session_id)
    submitted = submit_action(
        client,
        session_id,
        {"action_type": "MOVE_FORWARD"},
    ).json()
    stop_response = client.post(f"/api/v1/sessions/{session_id}/stop")
    assert stop_response.status_code == 200, stop_response.text

    response = client.get(f"/api/v1/sessions/{session_id}/actions")

    assert response.status_code == 200, response.text
    assert response.json()["actions"][0]["request_id"] == submitted["request_id"]


def test_get_pending_actions_for_unknown_session_returns_not_found(
    client: TestClient,
) -> None:
    """Return 404 when listing actions for an unknown session."""
    response = client.get(f"/api/v1/sessions/{uuid4()}/actions")

    assert response.status_code == 404
