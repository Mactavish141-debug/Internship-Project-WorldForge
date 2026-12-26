"""Pydantic models for WebRTC signaling."""

from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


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