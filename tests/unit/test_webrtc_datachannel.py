
"""Unit tests for WebRTC DataChannel action processing."""

import json
from uuid import uuid4

import pytest

from backend.services.action_manager import ActionManager
from backend.services.session_manager import SessionManager
from backend.services.webrtc_manager import WebRTCManager


class FakeDataChannel:
    """Simulate a WebRTC DataChannel without a real connection."""

    def __init__(self, ready_state: str = "open") -> None:
        self.readyState = ready_state
        self.sent_messages: list[str] = []

    def send(self, message: str) -> None:
        """Store outgoing messages for test assertions."""
        self.sent_messages.append(message)


@pytest.fixture
def managers() -> tuple[SessionManager, ActionManager]:
    """Provide isolated session and action managers."""
    return SessionManager(), ActionManager()


@pytest.fixture
def running_session(
    managers: tuple[SessionManager, ActionManager],
):
    """Create and start a simulation session."""
    session_manager, _ = managers

    session = session_manager.create_session("test-world")
    session_manager.start_session(session.session_id)

    return session


@pytest.fixture
def webrtc_manager() -> WebRTCManager:
    """Provide a WebRTC manager instance."""
    return WebRTCManager()


def send_action(
    manager: WebRTCManager,
    channel: FakeDataChannel,
    session_id,
    session_manager: SessionManager | None,
    action_manager: ActionManager | None,
    action_type: str = "MOVE_FORWARD",
) -> None:
    """Send a JSON action message through the DataChannel handler."""
    message = json.dumps(
        {
            "type": "action",
            "request": {
                "action_type": action_type,
            },
        }
    )

    manager._handle_datachannel_message(
        channel=channel,
        message=message,
        session_id=session_id,
        session_manager=session_manager,
        action_manager=action_manager,
    )


def test_valid_action_is_accepted(
    webrtc_manager: WebRTCManager,
    managers: tuple[SessionManager, ActionManager],
    running_session,
) -> None:
    """Accept a valid action and return an acknowledgement."""
    session_manager, action_manager = managers
    channel = FakeDataChannel()

    send_action(
        webrtc_manager,
        channel,
        running_session.session_id,
        session_manager,
        action_manager,
    )

    assert len(channel.sent_messages) == 1

    acknowledgement = json.loads(channel.sent_messages[0])

    assert acknowledgement["type"] == "action_ack"
    assert acknowledgement["success"] is True
    assert acknowledgement["action_type"] == "MOVE_FORWARD"
    assert acknowledgement["status"] == "ACCEPTED"
    assert acknowledgement["request_id"]


def test_accepted_action_enters_shared_action_queue(
    webrtc_manager: WebRTCManager,
    managers: tuple[SessionManager, ActionManager],
    running_session,
) -> None:
    """Ensure the accepted action is available in the action queue."""
    session_manager, action_manager = managers
    channel = FakeDataChannel()

    send_action(
        webrtc_manager,
        channel,
        running_session.session_id,
        session_manager,
        action_manager,
    )

    queue = action_manager.list_pending_actions(
        running_session.session_id
    )

    assert queue.pending_count == 1
    assert queue.actions[0].action_type.value == "MOVE_FORWARD"


def test_valid_vector_action_is_accepted(
    webrtc_manager: WebRTCManager,
    managers: tuple[SessionManager, ActionManager],
    running_session,
) -> None:
    """Accept a valid MOVE_VECTOR action."""
    session_manager, action_manager = managers
    channel = FakeDataChannel()

    message = json.dumps(
        {
            "type": "action",
            "request": {
                "action_type": "MOVE_VECTOR",
                "vector": {
                    "x": 0.5,
                    "y": 0.0,
                    "z": -0.5,
                },
            },
        }
    )

    webrtc_manager._handle_datachannel_message(
        channel,
        message,
        running_session.session_id,
        session_manager,
        action_manager,
    )

    acknowledgement = json.loads(channel.sent_messages[0])

    assert acknowledgement["type"] == "action_ack"

    queued = action_manager.list_pending_actions(
        running_session.session_id
    )

    assert queued.actions[0].vector.x == 0.5
    assert queued.actions[0].vector.z == -0.5


def test_invalid_json_returns_error(
    webrtc_manager: WebRTCManager,
    managers: tuple[SessionManager, ActionManager],
    running_session,
) -> None:
    """Reject messages that are not valid JSON."""
    session_manager, action_manager = managers
    channel = FakeDataChannel()

    webrtc_manager._handle_datachannel_message(
        channel,
        "{invalid-json",
        running_session.session_id,
        session_manager,
        action_manager,
    )

    error = json.loads(channel.sent_messages[0])

    assert error["type"] == "error"
    assert error["code"] == "INVALID_JSON"


def test_invalid_utf8_returns_error(
    webrtc_manager: WebRTCManager,
    managers: tuple[SessionManager, ActionManager],
    running_session,
) -> None:
    """Reject byte messages that cannot be decoded as UTF-8."""
    session_manager, action_manager = managers
    channel = FakeDataChannel()

    webrtc_manager._handle_datachannel_message(
        channel,
        b"\xff\xfe",
        running_session.session_id,
        session_manager,
        action_manager,
    )

    error = json.loads(channel.sent_messages[0])

    assert error["code"] == "INVALID_MESSAGE"


@pytest.mark.parametrize(
    "payload",
    [
        {"type": "unknown", "request": {"action_type": "MOVE_FORWARD"}},
        {"type": "action", "request": {"action_type": "FLY"}},
        {"type": "action", "request": {"action_type": "MOVE_VECTOR"}},
        {
            "type": "action",
            "request": {
                "action_type": "MOVE_VECTOR",
                "vector": {"x": 0, "y": 0, "z": 0},
            },
        },
    ],
)
def test_invalid_action_message_returns_error(
    webrtc_manager: WebRTCManager,
    managers: tuple[SessionManager, ActionManager],
    running_session,
    payload: dict,
) -> None:
    """Reject messages that do not satisfy the action schema."""
    session_manager, action_manager = managers
    channel = FakeDataChannel()

    webrtc_manager._handle_datachannel_message(
        channel,
        json.dumps(payload),
        running_session.session_id,
        session_manager,
        action_manager,
    )

    error = json.loads(channel.sent_messages[0])

    assert error["type"] == "error"
    assert error["code"] == "INVALID_ACTION"


def test_unknown_session_returns_error(
    webrtc_manager: WebRTCManager,
    managers: tuple[SessionManager, ActionManager],
) -> None:
    """Reject actions targeting a nonexistent session."""
    session_manager, action_manager = managers
    channel = FakeDataChannel()

    send_action(
        webrtc_manager,
        channel,
        uuid4(),
        session_manager,
        action_manager,
    )

    error = json.loads(channel.sent_messages[0])

    assert error["code"] == "SESSION_NOT_FOUND"


def test_created_session_returns_error(
    webrtc_manager: WebRTCManager,
    managers: tuple[SessionManager, ActionManager],
) -> None:
    """Reject actions before a session starts."""
    session_manager, action_manager = managers
    session = session_manager.create_session("test-world")
    channel = FakeDataChannel()

    send_action(
        webrtc_manager,
        channel,
        session.session_id,
        session_manager,
        action_manager,
    )

    error = json.loads(channel.sent_messages[0])

    assert error["code"] == "SESSION_NOT_RUNNING"


def test_stopped_session_returns_error(
    webrtc_manager: WebRTCManager,
    managers: tuple[SessionManager, ActionManager],
    running_session,
) -> None:
    """Reject actions after a session has stopped."""
    session_manager, action_manager = managers

    session_manager.stop_session(running_session.session_id)
    channel = FakeDataChannel()

    send_action(
        webrtc_manager,
        channel,
        running_session.session_id,
        session_manager,
        action_manager,
    )

    error = json.loads(channel.sent_messages[0])

    assert error["code"] == "SESSION_NOT_RUNNING"


def test_full_action_queue_returns_error(
    webrtc_manager: WebRTCManager,
    managers: tuple[SessionManager, ActionManager],
    running_session,
) -> None:
    """Return an error when the action queue has reached capacity."""
    session_manager, _ = managers
    action_manager = ActionManager(capacity=1)

    channel = FakeDataChannel()

    send_action(
        webrtc_manager,
        channel,
        running_session.session_id,
        session_manager,
        action_manager,
    )

    send_action(
        webrtc_manager,
        channel,
        running_session.session_id,
        session_manager,
        action_manager,
    )

    assert len(channel.sent_messages) == 2

    acknowledgement = json.loads(channel.sent_messages[0])
    error = json.loads(channel.sent_messages[1])

    assert acknowledgement["type"] == "action_ack"
    assert error["code"] == "QUEUE_FULL"


@pytest.mark.parametrize(
    "session_manager,action_manager",
    [
        (None, ActionManager()),
        (SessionManager(), None),
        (None, None),
    ],
)
def test_missing_dependencies_return_error(
    webrtc_manager: WebRTCManager,
    running_session,
    session_manager,
    action_manager,
) -> None:
    """Return a service error when dependencies are missing."""
    channel = FakeDataChannel()

    send_action(
        webrtc_manager,
        channel,
        running_session.session_id,
        session_manager,
        action_manager,
    )

    error = json.loads(channel.sent_messages[0])

    assert error["code"] == "SERVICE_UNAVAILABLE"


def test_closed_channel_does_not_send_messages(
    webrtc_manager: WebRTCManager,
    managers: tuple[SessionManager, ActionManager],
    running_session,
) -> None:
    """Ignore messages when the DataChannel is not open."""
    session_manager, action_manager = managers
    channel = FakeDataChannel(ready_state="closed")

    send_action(
        webrtc_manager,
        channel,
        running_session.session_id,
        session_manager,
        action_manager,
    )

    assert channel.sent_messages == []

    queue = action_manager.list_pending_actions(
        running_session.session_id
    )

    assert queue.pending_count == 0


def test_invalid_message_does_not_enter_action_queue(
    webrtc_manager: WebRTCManager,
    managers: tuple[SessionManager, ActionManager],
    running_session,
) -> None:
    """Ensure rejected messages do not create queued actions."""
    session_manager, action_manager = managers
    channel = FakeDataChannel()

    webrtc_manager._handle_datachannel_message(
        channel,
        "not-json",
        running_session.session_id,
        session_manager,
        action_manager,
    )

    queue = action_manager.list_pending_actions(
        running_session.session_id
    )

    assert queue.pending_count == 0
