
"""WebRTC peer connection lifecycle management."""

import asyncio
import logging
from uuid import UUID

from aiortc import (
    RTCConfiguration,
    RTCIceServer,
    RTCPeerConnection,
    RTCSessionDescription,
)

from backend.config.settings import settings
from backend.schemas.webrtc import WebRTCAnswerResponse


logger = logging.getLogger(__name__)


class WebRTCConnectionError(RuntimeError):
    """Raised when WebRTC negotiation or connection management fails."""


class WebRTCConnectionAlreadyExistsError(WebRTCConnectionError):
    """Raised when a session already has an active WebRTC connection."""


class WebRTCManager:
    """Manage WebRTC peer connections associated with simulation sessions."""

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

    async def create_answer(
        self,
        session_id: UUID,
        offer_sdp: str,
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

                await peer_connection.setRemoteDescription(
                    RTCSessionDescription(
                        sdp=offer_sdp,
                        type="offer",
                    )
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
                "Removed WebRTC connection for session %s",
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
