
"""Pydantic models for WebRTC signaling and DataChannel messages."""

from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from backend.schemas.action import ActionCreateRequest, ActionType


class WebRTCOfferRequest(BaseModel):
    """SDP offer submitted by the frontend."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    sdp: str = Field(min_length=1)
    type: str = Field(default="offer", pattern="^offer$")


class WebRTCAnswerResponse(BaseModel):
    """SDP answer returned by the backend."""

    session_id: UUID
    sdp: str
    type: str = "answer"


class DataChannelActionMessage(BaseModel):
    """Action command received through a WebRTC DataChannel."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    type: Literal["action"]
    request: ActionCreateRequest


class DataChannelActionAcknowledgement(BaseModel):
    """Acknowledgement sent after an action enters the queue."""

    type: Literal["action_ack"] = "action_ack"
    success: Literal[True] = True
    request_id: UUID
    action_type: ActionType
    status: Literal["ACCEPTED"] = "ACCEPTED"


class DataChannelErrorMessage(BaseModel):
    """Error response sent when a DataChannel message is rejected."""

    type: Literal["error"] = "error"
    success: Literal[False] = False
    code: str
    message: str
