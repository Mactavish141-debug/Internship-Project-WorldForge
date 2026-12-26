
"""API tests for WebRTC signaling."""

from collections.abc import Iterator
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from backend.api.main import app
from backend.api.routes.actions import get_action_manager
from backend.api.routes.sessions import get_session_manager
from backend.api.routes.webrtc import get_webrtc_manager
from backend.schemas.webrtc import WebRTCAnswerResponse
from backend.services.action_manager import ActionManager
from backend.services.session_manager import SessionManager
from backend.services.webrtc_manager import (
    WebRTCConnectionAlreadyExistsError,
    WebRTCConnectionError,
)


class FakeWebRTCManager:
    """Mock WebRTC manager for API integration tests."""

    def __init__(self):
        self.error = None
        self.calls = []

    async def create_answer(
        self,
        session_id,
        offer_sdp,
        session_manager=None,
        action_manager=None,
    ):
        """Record the signaling request and return a mock answer."""

        self.calls.append(
            (
                session_id,
                offer_sdp,
                session_manager,
                action_manager,
            )
        )

        if self.error is not None:
            raise self.error

        return WebRTCAnswerResponse(
            session_id=session_id,
            sdp="mock-answer-sdp",
            type="answer",
        )


@pytest.fixture
def client() -> Iterator[tuple[TestClient, FakeWebRTCManager]]:
    """Provide isolated session, action, and WebRTC managers."""

    session_manager = SessionManager()
    action_manager = ActionManager()
    fake_webrtc_manager = FakeWebRTCManager()

    app.dependency_overrides[get_session_manager] = (
        lambda: session_manager
    )
    app.dependency_overrides[get_action_manager] = (
        lambda: action_manager
    )
    app.dependency_overrides[get_webrtc_manager] = (
        lambda: fake_webrtc_manager
    )

    try:
        with TestClient(app) as test_client:
            yield test_client, fake_webrtc_manager
    finally:
        app.dependency_overrides.pop(get_session_manager, None)
        app.dependency_overrides.pop(get_action_manager, None)
        app.dependency_overrides.pop(get_webrtc_manager, None)


def create_session(client: TestClient) -> str:
    """Create a simulation session and return its ID."""

    response = client.post(
        "/api/v1/sessions",
        json={"environment_name": "test-world"},
    )

    assert response.status_code == 201, response.text

    return response.json()["session_id"]


def start_session(client: TestClient, session_id: str) -> None:
    """Start a simulation session."""

    response = client.post(
        f"/api/v1/sessions/{session_id}/start"
    )

    assert response.status_code == 200, response.text


def submit_offer(
    client: TestClient,
    session_id: str,
    sdp: str = "mock-offer-sdp",
):
    """Submit an SDP offer to the WebRTC endpoint."""

    return client.post(
        f"/api/v1/sessions/{session_id}/webrtc/offer",
        json={
            "sdp": sdp,
            "type": "offer",
        },
    )


def test_submit_valid_offer_returns_answer(client):
    """Return an SDP answer for a running simulation session."""

    test_client, manager = client

    session_id = create_session(test_client)
    start_session(test_client, session_id)

    response = submit_offer(test_client, session_id)

    assert response.status_code == 200, response.text

    result = response.json()

    assert result["session_id"] == session_id
    assert result["sdp"] == "mock-answer-sdp"
    assert result["type"] == "answer"

    assert len(manager.calls) == 1
    assert manager.calls[0][1] == "mock-offer-sdp"


def test_offer_passes_shared_managers_to_webrtc_manager(client):
    """Pass the shared session and action managers to WebRTC."""

    test_client, manager = client

    session_id = create_session(test_client)
    start_session(test_client, session_id)

    response = submit_offer(test_client, session_id)

    assert response.status_code == 200, response.text

    assert len(manager.calls) == 1

    _, _, session_manager, action_manager = manager.calls[0]

    assert session_manager is not None
    assert isinstance(session_manager, SessionManager)

    assert action_manager is not None
    assert isinstance(action_manager, ActionManager)


def test_offer_for_unknown_session_returns_not_found(client):
    """Return 404 when the requested session does not exist."""

    test_client, manager = client

    response = submit_offer(
        test_client,
        str(uuid4()),
    )

    assert response.status_code == 404
    assert manager.calls == []


def test_offer_for_created_session_returns_conflict(client):
    """Reject WebRTC negotiation before the session starts."""

    test_client, manager = client

    session_id = create_session(test_client)

    response = submit_offer(test_client, session_id)

    assert response.status_code == 409
    assert "running" in response.json()["detail"].lower()
    assert manager.calls == []


def test_offer_for_stopped_session_returns_conflict(client):
    """Reject WebRTC negotiation after a session stops."""

    test_client, manager = client

    session_id = create_session(test_client)
    start_session(test_client, session_id)

    stop_response = test_client.post(
        f"/api/v1/sessions/{session_id}/stop"
    )

    assert stop_response.status_code == 200, stop_response.text

    response = submit_offer(test_client, session_id)

    assert response.status_code == 409
    assert manager.calls == []


def test_duplicate_connection_returns_conflict(client):
    """Return 409 when the session already has an active connection."""

    test_client, manager = client

    session_id = create_session(test_client)
    start_session(test_client, session_id)

    manager.error = WebRTCConnectionAlreadyExistsError(
        "Session already has an active WebRTC connection."
    )

    response = submit_offer(test_client, session_id)

    assert response.status_code == 409
    assert "already has an active" in response.json()["detail"]


def test_failed_negotiation_returns_internal_server_error(client):
    """Return 500 when WebRTC negotiation fails."""

    test_client, manager = client

    session_id = create_session(test_client)
    start_session(test_client, session_id)

    manager.error = WebRTCConnectionError(
        "Failed to negotiate WebRTC connection."
    )

    response = submit_offer(test_client, session_id)

    assert response.status_code == 500
    assert "Failed to negotiate" in response.json()["detail"]


@pytest.mark.parametrize(
    "payload",
    [
        pytest.param({}, id="missing-sdp"),
        pytest.param(
            {"sdp": "", "type": "offer"},
            id="empty-sdp",
        ),
        pytest.param(
            {"sdp": "mock-offer-sdp", "type": "answer"},
            id="wrong-description-type",
        ),
    ],
)
def test_invalid_offer_returns_unprocessable_entity(client, payload):
    """Reject invalid SDP offer request payloads."""

    test_client, manager = client

    session_id = create_session(test_client)
    start_session(test_client, session_id)

    response = test_client.post(
        f"/api/v1/sessions/{session_id}/webrtc/offer",
        json=payload,
    )

    assert response.status_code == 422
    assert manager.calls == []
