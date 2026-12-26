
"""WebRTC peer connection and DataChannel lifecycle management."""

import asyncio
import json
import logging
from json import JSONDecodeError
from uuid import UUID

from aiortc import (
    RTCConfiguration,
    RTCIceServer,
    RTCPeerConnection,
    RTCSessionDescription,
)
from pydantic import ValidationError

from backend.config.settings import settings
from backend.schemas.session import SessionStatus
from backend.schemas.webrtc import (
    DataChannelActionAcknowledgement,
    DataChannelActionMessage,
    DataChannelErrorMessage,
    WebRTCAnswerResponse,
)
from backend.services.action_manager import (
    ActionManager,
    ActionQueueFullError,
)
from backend.services.session_manager import (
    SessionManager,
    SessionNotFoundError,
)
from backend.services.video_track import WarehouseVideoTrack


logger = logging.getLogger(__name__)


class WebRTCConnectionError(RuntimeError):
    """Raised when WebRTC negotiation or connection management fails."""


class WebRTCConnectionAlreadyExistsError(WebRTCConnectionError):
    """Raised when a session already has an active WebRTC connection."""


class WebRTCManager:
    """Manage WebRTC peer connections and DataChannel communication."""

    def __init__(self) -> None:
        self._connections: dict[UUID, RTCPeerConnection] = {}
        self._lock = asyncio.Lock()

    def _build_ice_configuration(self) -> RTCConfiguration:
        """Build ICE server configuration from application settings."""

        ice_servers = [
            RTCIceServer(urls=settings.stun_server_url)
        ]

        if settings.turn_server_url:
            ice_servers.append(
                RTCIceServer(
                    urls=settings.turn_server_url,
                    username=settings.turn_username,
                    credential=settings.turn_password,
                )
            )

        return RTCConfiguration(iceServers=ice_servers)

    @staticmethod
    def _offer_requests_video(offer_sdp: str) -> bool:
        """Check whether the SDP offer contains a video media section."""

        return any(
            line.strip().lower().startswith("m=video ")
            for line in offer_sdp.splitlines()
        )

    async def create_answer(
        self,
        session_id: UUID,
        offer_sdp: str,
        session_manager: SessionManager | None = None,
        action_manager: ActionManager | None = None,
    ) -> WebRTCAnswerResponse:
        """Accept an SDP offer and generate an SDP answer."""

        async with self._lock:
            existing_connection = self._connections.get(session_id)

            if existing_connection is not None:
                if existing_connection.connectionState not in (
                    "closed",
                    "failed",
                ):
                    raise WebRTCConnectionAlreadyExistsError(
                        f"Session {session_id} already has an active "
                        "WebRTC connection."
                    )

                self._connections.pop(session_id, None)
                await existing_connection.close()

            peer_connection = RTCPeerConnection(
                configuration=self._build_ice_configuration()
            )

            try:
                self._connections[session_id] = peer_connection

                @peer_connection.on("connectionstatechange")
                async def on_connection_state_change() -> None:
                    state = peer_connection.connectionState

                    logger.info(
                        "WebRTC connection for session %s changed to %s",
                        session_id,
                        state,
                    )

                    if state in ("failed", "closed"):
                        asyncio.create_task(
                            self._remove_connection_if_current(
                                session_id,
                                peer_connection,
                            )
                        )

                @peer_connection.on("datachannel")
                def on_datachannel(channel) -> None:
                    """Register handlers for a frontend-created DataChannel."""

                    logger.info(
                        "DataChannel '%s' opened for session %s",
                        channel.label,
                        session_id,
                    )

                    @channel.on("message")
                    def on_message(message) -> None:
                        """Process an incoming action message."""

                        self._handle_datachannel_message(
                            channel=channel,
                            message=message,
                            session_id=session_id,
                            session_manager=session_manager,
                            action_manager=action_manager,
                        )

                    @channel.on("close")
                    def on_channel_close() -> None:
                        logger.info(
                            "DataChannel closed for session %s",
                            session_id,
                        )

                await peer_connection.setRemoteDescription(
                    RTCSessionDescription(
                        sdp=offer_sdp,
                        type="offer",
                    )
                )

                if self._offer_requests_video(offer_sdp):
                    peer_connection.addTrack(
                        WarehouseVideoTrack()
                    )

                    logger.info(
                        "Warehouse video track attached for session %s",
                        session_id,
                    )

                answer = await peer_connection.createAnswer()

                await peer_connection.setLocalDescription(answer)

                if peer_connection.localDescription is None:
                    raise WebRTCConnectionError(
                        "Failed to generate a local SDP answer."
                    )

                logger.info(
                    "WebRTC SDP negotiation completed for session %s",
                    session_id,
                )

                return WebRTCAnswerResponse(
                    session_id=session_id,
                    sdp=peer_connection.localDescription.sdp,
                    type=peer_connection.localDescription.type,
                )

            except Exception as exc:
                if self._connections.get(session_id) is peer_connection:
                    self._connections.pop(session_id, None)

                await peer_connection.close()

                if isinstance(exc, WebRTCConnectionError):
                    raise

                logger.exception(
                    "WebRTC negotiation failed for session %s",
                    session_id,
                )

                raise WebRTCConnectionError(
                    "Failed to negotiate WebRTC connection."
                ) from exc

    def _send_datachannel_error(
        self,
        channel,
        code: str,
        message: str,
    ) -> None:
        """Send a structured error if the DataChannel is open."""

        if channel.readyState != "open":
            return

        error = DataChannelErrorMessage(
            code=code,
            message=message,
        )

        channel.send(
            error.model_dump_json()
        )

    def _handle_datachannel_message(
        self,
        channel,
        message: str | bytes,
        session_id: UUID,
        session_manager: SessionManager | None,
        action_manager: ActionManager | None,
    ) -> None:
        """Validate, enqueue, and acknowledge a frontend action."""

        if channel.readyState != "open":
            logger.warning(
                "Received a message on a non-open DataChannel for %s",
                session_id,
            )
            return

        if session_manager is None or action_manager is None:
            self._send_datachannel_error(
                channel,
                "SERVICE_UNAVAILABLE",
                "Action processing services are not configured.",
            )
            return

        if isinstance(message, bytes):
            try:
                message = message.decode("utf-8")
            except UnicodeDecodeError:
                self._send_datachannel_error(
                    channel,
                    "INVALID_MESSAGE",
                    "The message must contain valid UTF-8 text.",
                )
                return

        try:
            payload = json.loads(message)
        except (JSONDecodeError, TypeError):
            self._send_datachannel_error(
                channel,
                "INVALID_JSON",
                "The message must contain valid JSON.",
            )
            return

        try:
            action_message = DataChannelActionMessage.model_validate(
                payload
            )
        except ValidationError:
            self._send_datachannel_error(
                channel,
                "INVALID_ACTION",
                "The action message has an invalid structure or action.",
            )
            return

        try:
            session = session_manager.get_session(session_id)
        except SessionNotFoundError:
            self._send_datachannel_error(
                channel,
                "SESSION_NOT_FOUND",
                "The requested simulation session does not exist.",
            )
            return

        if session.status is not SessionStatus.RUNNING:
            self._send_datachannel_error(
                channel,
                "SESSION_NOT_RUNNING",
                "Actions can only be submitted to running sessions.",
            )
            return

        try:
            action = action_manager.enqueue_action(
                session_id,
                action_message.request,
            )
        except ActionQueueFullError:
            self._send_datachannel_error(
                channel,
                "QUEUE_FULL",
                "The action queue is full. Try again later.",
            )
            return

        acknowledgement = DataChannelActionAcknowledgement(
            request_id=action.request_id,
            action_type=action.action_type,
        )

        channel.send(
            acknowledgement.model_dump_json()
        )

        logger.info(
            "Accepted DataChannel action %s for session %s",
            action.action_type.value,
            session_id,
        )

    async def _remove_connection_if_current(
        self,
        session_id: UUID,
        expected_connection: RTCPeerConnection,
    ) -> bool:
        """Remove a connection only if it is still the registered one."""

        async with self._lock:
            current_connection = self._connections.get(session_id)

            if current_connection is not expected_connection:
                return False

            self._connections.pop(session_id, None)

            await expected_connection.close()

            logger.info(
                "Removed connection for session %s",
                session_id,
            )

            return True

    async def close_connection(self, session_id: UUID) -> bool:
        """Close and remove a session's peer connection."""

        async with self._lock:
            peer_connection = self._connections.pop(session_id, None)

            if peer_connection is None:
                return False

            await peer_connection.close()

            logger.info(
                "Closed WebRTC connection for session %s",
                session_id,
            )

            return True

    async def close_all_connections(self) -> None:
        """Close all peer connections managed by this instance."""

        async with self._lock:
            connections = list(self._connections.items())
            self._connections.clear()

            for session_id, peer_connection in connections:
                await peer_connection.close()

                logger.info(
                    "Closed WebRTC connection for session %s",
                    session_id,
                )

    def get_connection_state(self, session_id: UUID) -> str | None:
        """Return the current peer connection state."""

        peer_connection = self._connections.get(session_id)

        if peer_connection is None:
            return None

        return peer_connection.connectionState
