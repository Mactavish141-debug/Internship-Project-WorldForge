
"""API routes for WebRTC signaling."""

import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from backend.api.routes.actions import get_action_manager
from backend.api.routes.sessions import get_session_manager
from backend.schemas.session import SessionStatus
from backend.schemas.webrtc import (
    WebRTCAnswerResponse,
    WebRTCOfferRequest,
)
from backend.services.action_manager import ActionManager
from backend.services.session_manager import SessionManager
from backend.services.webrtc_manager import (
    WebRTCConnectionAlreadyExistsError,
    WebRTCConnectionError,
    WebRTCManager,
)


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/sessions",
    tags=["webrtc"],
)

webrtc_manager = WebRTCManager()


def get_webrtc_manager() -> WebRTCManager:
    """Provide the process-wide WebRTC manager."""

    return webrtc_manager


@router.post(
    "/{session_id}/webrtc/offer",
    response_model=WebRTCAnswerResponse,
    status_code=status.HTTP_200_OK,
)
async def create_webrtc_offer(
    session_id: UUID,
    request: WebRTCOfferRequest,
    session_manager: SessionManager = Depends(get_session_manager),
    action_manager: ActionManager = Depends(get_action_manager),
    manager: WebRTCManager = Depends(get_webrtc_manager),
) -> WebRTCAnswerResponse:
    """Accept an SDP offer and return a backend SDP answer."""

    session = session_manager.get_session(session_id)

    if session.status is not SessionStatus.RUNNING:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "WebRTC connections can only be established for running "
                f"sessions. Current status: {session.status.value}."
            ),
        )

    try:
        answer = await manager.create_answer(
            session_id=session_id,
            offer_sdp=request.sdp,
            session_manager=session_manager,
            action_manager=action_manager,
        )

        return answer

    except WebRTCConnectionAlreadyExistsError as exc:
        logger.warning(
            "Duplicate WebRTC connection requested for session %s",
            session_id,
        )

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    except WebRTCConnectionError as exc:
        logger.warning(
            "WebRTC signaling failed for session %s: %s",
            session_id,
            exc,
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc
