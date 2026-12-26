
"""Unit tests for WebRTC connection management."""

from types import SimpleNamespace
from uuid import uuid4

import pytest

from backend.services import webrtc_manager as webrtc_module
from backend.services.webrtc_manager import (
    WebRTCConnectionError,
    WebRTCManager,
)


@pytest.fixture
def anyio_backend():
    """Run asynchronous tests using asyncio."""
    return "asyncio"


class FakePeerConnection:
    """Mock WebRTC peer connection for isolated unit testing."""

    def __init__(self, configuration=None, fail_negotiation=False):
        self.configuration = configuration
        self.connectionState = "new"
        self.localDescription = None
        self.remote_description = None
        self.closed = False
        self.fail_negotiation = fail_negotiation
        self.event_handlers = {}
        self.added_tracks = []

    async def setRemoteDescription(self, description):
        if self.fail_negotiation:
            raise RuntimeError("Simulated SDP negotiation failure")

        self.remote_description = description

    def addTrack(self, track):
        """Record a track attached to the peer connection."""
        self.added_tracks.append(track)

    async def createAnswer(self):
        return SimpleNamespace(
            sdp="mock-answer-sdp",
            type="answer",
        )

    async def setLocalDescription(self, description):
        self.localDescription = description

    async def close(self):
        self.closed = True
        self.connectionState = "closed"

    def on(self, event_name):
        """Register an event handler."""

        def decorator(handler):
            self.event_handlers[event_name] = handler
            return handler

        return decorator


@pytest.fixture
def peer_connections(monkeypatch):
    """Replace real aiortc connections with controllable fake connections."""

    created_connections = []

    def fake_peer_connection(configuration=None):
        connection = FakePeerConnection(
            configuration=configuration
        )
        created_connections.append(connection)
        return connection

    monkeypatch.setattr(
        webrtc_module,
        "RTCPeerConnection",
        fake_peer_connection,
    )

    return created_connections


@pytest.mark.anyio
async def test_create_answer_success(peer_connections):
    """A valid SDP offer should produce an SDP answer."""

    manager = WebRTCManager()
    session_id = uuid4()

    result = await manager.create_answer(
        session_id=session_id,
        offer_sdp="mock-offer-sdp",
    )

    connection = peer_connections[0]

    assert result.session_id == session_id
    assert result.sdp == "mock-answer-sdp"
    assert result.type == "answer"

    assert connection.remote_description.sdp == "mock-offer-sdp"
    assert connection.remote_description.type == "offer"

    assert manager.get_connection_state(session_id) == "new"


@pytest.mark.anyio
async def test_video_track_attached_when_offer_requests_video(
    peer_connections,
    monkeypatch,
):
    """Attach a warehouse video track when the SDP requests video."""

    fake_track = object()

    monkeypatch.setattr(
        webrtc_module,
        "WarehouseVideoTrack",
        lambda: fake_track,
    )

    manager = WebRTCManager()
    session_id = uuid4()

    offer_sdp = (
        "v=0\r\n"
        "m=video 9 UDP/TLS/RTP/SAVPF 96\r\n"
    )

    await manager.create_answer(
        session_id=session_id,
        offer_sdp=offer_sdp,
    )

    connection = peer_connections[0]

    assert len(connection.added_tracks) == 1
    assert connection.added_tracks[0] is fake_track


@pytest.mark.anyio
async def test_video_track_not_attached_without_video_offer(
    peer_connections,
    monkeypatch,
):
    """Do not attach a video track when the SDP has no video section."""

    def unexpected_track_creation():
        pytest.fail("Video track should not be created for this offer.")

    monkeypatch.setattr(
        webrtc_module,
        "WarehouseVideoTrack",
        unexpected_track_creation,
    )

    manager = WebRTCManager()
    session_id = uuid4()

    offer_sdp = (
        "v=0\r\n"
        "m=application 9 UDP/DTLS/SCTP webrtc-datachannel\r\n"
    )

    await manager.create_answer(
        session_id=session_id,
        offer_sdp=offer_sdp,
    )

    connection = peer_connections[0]

    assert connection.added_tracks == []


@pytest.mark.anyio
async def test_duplicate_connection_is_rejected(peer_connections):
    """A session must not have two active WebRTC connections."""

    manager = WebRTCManager()
    session_id = uuid4()

    await manager.create_answer(
        session_id=session_id,
        offer_sdp="first-offer",
    )

    with pytest.raises(
        WebRTCConnectionError,
        match="already has an active WebRTC connection",
    ):
        await manager.create_answer(
            session_id=session_id,
            offer_sdp="second-offer",
        )

    assert len(peer_connections) == 1


@pytest.mark.anyio
async def test_close_connection(peer_connections):
    """Closing a connection should remove it from the manager."""

    manager = WebRTCManager()
    session_id = uuid4()

    await manager.create_answer(
        session_id=session_id,
        offer_sdp="mock-offer-sdp",
    )

    connection = peer_connections[0]

    result = await manager.close_connection(session_id)

    assert result is True
    assert connection.closed is True
    assert manager.get_connection_state(session_id) is None


@pytest.mark.anyio
async def test_close_missing_connection_returns_false():
    """Closing a nonexistent connection should return False."""

    manager = WebRTCManager()

    result = await manager.close_connection(uuid4())

    assert result is False


@pytest.mark.anyio
async def test_failed_negotiation_closes_connection(monkeypatch):
    """A failed SDP negotiation should close the created peer."""

    created_connections = []

    def failing_peer_connection(configuration=None):
        connection = FakePeerConnection(
            configuration=configuration,
            fail_negotiation=True,
        )
        created_connections.append(connection)
        return connection

    monkeypatch.setattr(
        webrtc_module,
        "RTCPeerConnection",
        failing_peer_connection,
    )

    manager = WebRTCManager()
    session_id = uuid4()

    with pytest.raises(
        WebRTCConnectionError,
        match="Failed to negotiate WebRTC connection",
    ):
        await manager.create_answer(
            session_id=session_id,
            offer_sdp="invalid-offer",
        )

    assert len(created_connections) == 1
    assert created_connections[0].closed is True
    assert manager.get_connection_state(session_id) is None


@pytest.mark.anyio
async def test_close_all_connections(peer_connections):
    """All managed connections should be closed and removed."""

    manager = WebRTCManager()

    first_session = uuid4()
    second_session = uuid4()

    await manager.create_answer(
        session_id=first_session,
        offer_sdp="first-offer",
    )

    await manager.create_answer(
        session_id=second_session,
        offer_sdp="second-offer",
    )

    await manager.close_all_connections()

    assert len(peer_connections) == 2

    for connection in peer_connections:
        assert connection.closed is True

    assert manager.get_connection_state(first_session) is None
    assert manager.get_connection_state(second_session) is None


@pytest.mark.anyio
async def test_old_connection_cleanup_does_not_remove_new_connection(
    peer_connections,
):
    """An old connection must not remove a newer session connection."""

    manager = WebRTCManager()
    session_id = uuid4()

    await manager.create_answer(
        session_id=session_id,
        offer_sdp="first-offer",
    )

    old_connection = peer_connections[0]

    new_connection = FakePeerConnection()
    manager._connections[session_id] = new_connection

    result = await manager._remove_connection_if_current(
        session_id,
        old_connection,
    )

    assert result is False
    assert manager._connections[session_id] is new_connection
    assert new_connection.closed is False


def test_stun_configuration(peer_connections):
    """The manager should configure the default STUN server."""

    manager = WebRTCManager()

    configuration = manager._build_ice_configuration()

    assert len(configuration.iceServers) >= 1
    assert (
        configuration.iceServers[0].urls
        == "stun:stun.l.google.com:19302"
    )


def test_turn_configuration(monkeypatch):
    """Configured TURN server details should be included."""

    monkeypatch.setattr(
        webrtc_module.settings,
        "turn_server_url",
        "turn:example.com:3478",
    )

    monkeypatch.setattr(
        webrtc_module.settings,
        "turn_username",
        "test-user",
    )

    monkeypatch.setattr(
        webrtc_module.settings,
        "turn_password",
        "test-password",
    )

    manager = WebRTCManager()

    configuration = manager._build_ice_configuration()

    assert len(configuration.iceServers) == 2

    turn_server = configuration.iceServers[1]

    assert turn_server.urls == "turn:example.com:3478"
    assert turn_server.username == "test-user"
    assert turn_server.credential == "test-password"
