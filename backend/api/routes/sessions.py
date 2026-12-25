"""API routes for simulation session management."""

from uuid import UUID

from fastapi import APIRouter, Depends, Response, status

from backend.schemas.session import (
    SessionCreateRequest,
    SessionListResponse,
    SessionResponse,
)
from backend.services.session_manager import SessionManager

router = APIRouter(prefix="/sessions", tags=["sessions"])
session_manager = SessionManager()


def get_session_manager() -> SessionManager:
    """Provide the process-wide session manager."""
    return session_manager


@router.post(
    "",
    response_model=SessionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_session(
    request: SessionCreateRequest,
    manager: SessionManager = Depends(get_session_manager),
) -> SessionResponse:
    """Create a simulation session."""
    return manager.create_session(request.environment_name)


@router.get("", response_model=SessionListResponse)
def list_sessions(
    manager: SessionManager = Depends(get_session_manager),
) -> SessionListResponse:
    """List all simulation sessions."""
    return SessionListResponse(sessions=manager.list_sessions())


@router.get("/{session_id}", response_model=SessionResponse)
def get_session(
    session_id: UUID,
    manager: SessionManager = Depends(get_session_manager),
) -> SessionResponse:
    """Retrieve one simulation session."""
    return manager.get_session(session_id)


@router.post("/{session_id}/start", response_model=SessionResponse)
def start_session(
    session_id: UUID,
    manager: SessionManager = Depends(get_session_manager),
) -> SessionResponse:
    """Start a CREATED session."""
    return manager.start_session(session_id)


@router.post("/{session_id}/stop", response_model=SessionResponse)
def stop_session(
    session_id: UUID,
    manager: SessionManager = Depends(get_session_manager),
) -> SessionResponse:
    """Stop a CREATED or RUNNING session."""
    return manager.stop_session(session_id)


@router.delete(
    "/{session_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_model=None,
)
def delete_session(
    session_id: UUID,
    manager: SessionManager = Depends(get_session_manager),
) -> Response:
    """Delete a session when its state permits deletion."""
    manager.delete_session(session_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
