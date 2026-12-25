"""API routes for simulation action ingestion."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from backend.api.routes.sessions import get_session_manager
from backend.schemas.action import (
    ActionCreateRequest,
    ActionQueueResponse,
    ActionResponse,
)
from backend.schemas.session import SessionStatus
from backend.services.action_manager import ActionManager, ActionQueueFullError
from backend.services.session_manager import InvalidSessionStateError, SessionManager

router = APIRouter(prefix="/sessions", tags=["actions"])
action_manager = ActionManager()


def get_action_manager() -> ActionManager:
    """Provide the process-wide action manager."""
    return action_manager


@router.post(
    "/{session_id}/actions",
    response_model=ActionResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def submit_action(
    session_id: UUID,
    request: ActionCreateRequest,
    session_manager: SessionManager = Depends(get_session_manager),
    manager: ActionManager = Depends(get_action_manager),
) -> ActionResponse:
    """Submit an action for a running simulation session."""
    session = session_manager.get_session(session_id)
    if session.status is not SessionStatus.RUNNING:
        raise InvalidSessionStateError(
            f"Actions can only be submitted to running sessions; "
            f"session {session_id} is {session.status.value}."
        )

    try:
        return manager.enqueue_action(session_id, request)
    except ActionQueueFullError as exc:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=str(exc),
        ) from exc


@router.get(
    "/{session_id}/actions",
    response_model=ActionQueueResponse,
)
def list_pending_actions(
    session_id: UUID,
    session_manager: SessionManager = Depends(get_session_manager),
    manager: ActionManager = Depends(get_action_manager),
) -> ActionQueueResponse:
    """List pending actions for an existing simulation session."""
    session_manager.get_session(session_id)
    return manager.list_pending_actions(session_id)
