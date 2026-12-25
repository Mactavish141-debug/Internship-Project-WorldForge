"""In-memory lifecycle management for simulation sessions."""

from datetime import datetime, timezone
from threading import RLock
from uuid import UUID, uuid4

from backend.schemas.session import SessionResponse, SessionStatus


class SessionNotFoundError(LookupError):
    """Raised when an operation targets a session that does not exist."""

    def __init__(self, session_id: UUID) -> None:
        super().__init__(f"Session {session_id} was not found.")
        self.session_id = session_id


class InvalidSessionStateError(ValueError):
    """Raised when a lifecycle operation is invalid for the current state."""


class SessionManager:
    """Create and manage simulation sessions in process memory."""

    def __init__(self) -> None:
        self._sessions: dict[UUID, SessionResponse] = {}
        self._lock = RLock()

    def create_session(self, environment_name: str | None = None) -> SessionResponse:
        """Create a session with a unique identifier and UTC creation time."""
        with self._lock:
            session_id = uuid4()
            while session_id in self._sessions:
                session_id = uuid4()

            session = SessionResponse(
                session_id=session_id,
                status=SessionStatus.CREATED,
                created_at=datetime.now(timezone.utc),
                environment_name=environment_name,
            )
            self._sessions[session_id] = session
            return session.model_copy(deep=True)

    def get_session(self, session_id: UUID) -> SessionResponse:
        """Retrieve a session, raising if it does not exist."""
        with self._lock:
            return self._get_session(session_id).model_copy(deep=True)

    def list_sessions(self) -> list[SessionResponse]:
        """Return a snapshot of all sessions in creation order."""
        with self._lock:
            return [session.model_copy(deep=True) for session in self._sessions.values()]

    def start_session(self, session_id: UUID) -> SessionResponse:
        """Transition a CREATED session to RUNNING."""
        with self._lock:
            session = self._get_session(session_id)
            if session.status is not SessionStatus.CREATED:
                raise InvalidSessionStateError(
                    f"Cannot start session {session_id} while its status is "
                    f"{session.status.value}."
                )

            session.status = SessionStatus.RUNNING
            session.started_at = datetime.now(timezone.utc)
            return session.model_copy(deep=True)

    def stop_session(self, session_id: UUID) -> SessionResponse:
        """Stop a CREATED or RUNNING session."""
        with self._lock:
            session = self._get_session(session_id)
            if session.status not in (SessionStatus.CREATED, SessionStatus.RUNNING):
                raise InvalidSessionStateError(
                    f"Cannot stop session {session_id} while its status is "
                    f"{session.status.value}."
                )

            session.status = SessionStatus.STOPPED
            session.stopped_at = datetime.now(timezone.utc)
            return session.model_copy(deep=True)

    def delete_session(self, session_id: UUID) -> None:
        """Delete a CREATED or STOPPED session."""
        with self._lock:
            session = self._get_session(session_id)
            if session.status is SessionStatus.RUNNING:
                raise InvalidSessionStateError(
                    f"Cannot delete session {session_id} while it is RUNNING."
                )
            del self._sessions[session_id]

    def _get_session(self, session_id: UUID) -> SessionResponse:
        try:
            return self._sessions[session_id]
        except KeyError as exc:
            raise SessionNotFoundError(session_id) from exc
