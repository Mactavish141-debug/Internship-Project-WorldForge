"""Pydantic models for simulation sessions."""

from datetime import datetime
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class SessionStatus(str, Enum):
    """Available lifecycle states for a simulation session."""

    CREATED = "CREATED"
    RUNNING = "RUNNING"
    STOPPED = "STOPPED"


class SessionCreateRequest(BaseModel):
    """Input accepted when creating a simulation session."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    environment_name: str | None = Field(default=None, min_length=1, max_length=100)


class SessionResponse(BaseModel):
    """Public representation of a simulation session."""

    session_id: UUID
    status: SessionStatus
    created_at: datetime
    started_at: datetime | None = None
    stopped_at: datetime | None = None
    environment_name: str | None = None


class SessionListResponse(BaseModel):
    """Collection of simulation sessions."""

    sessions: list[SessionResponse]
