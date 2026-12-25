"""Pydantic models for simulation actions."""

from datetime import datetime, timezone
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class ActionType(str, Enum):
    """Types of actions that can be queued for a session."""

    MOVE_FORWARD = "MOVE_FORWARD"
    TURN_LEFT = "TURN_LEFT"
    TURN_RIGHT = "TURN_RIGHT"
    STOP = "STOP"
    PICK_OBJECT = "PICK_OBJECT"
    MOVE_VECTOR = "MOVE_VECTOR"


class ActionStatus(str, Enum):
    """Processing status for an accepted action."""

    ACCEPTED = "ACCEPTED"


class ActionVector(BaseModel):
    """Three-dimensional movement vector."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    x: float = Field(ge=-1.0, le=1.0)
    y: float = Field(ge=-1.0, le=1.0)
    z: float = Field(ge=-1.0, le=1.0)

    @model_validator(mode="after")
    def require_non_zero_vector(self) -> "ActionVector":
        """Reject vectors whose coordinates are all zero."""

        if self.x == 0.0 and self.y == 0.0 and self.z == 0.0:
            raise ValueError("vector must contain at least one non-zero coordinate")
        return self


class ActionCreateRequest(BaseModel):
    """Input accepted when queuing a simulation action."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    action_type: ActionType
    vector: ActionVector | None = None

    @model_validator(mode="after")
    def validate_action_vector(self) -> "ActionCreateRequest":
        """Require a vector only for MOVE_VECTOR actions."""

        if self.action_type == ActionType.MOVE_VECTOR:
            if self.vector is None:
                raise ValueError("MOVE_VECTOR requires a non-zero vector")
        elif self.vector is not None:
            raise ValueError("only MOVE_VECTOR actions may supply a vector")
        return self


class ActionResponse(BaseModel):
    """Public representation of an accepted simulation action."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    request_id: UUID
    session_id: UUID
    action_type: ActionType
    vector: ActionVector | None = None
    accepted_at: datetime
    status: ActionStatus

    @field_validator("accepted_at", mode="after")
    @classmethod
    def require_utc_aware_timestamp(cls, value: datetime) -> datetime:
        """Require a timezone-aware timestamp and normalize it to UTC."""

        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("accepted_at must be timezone-aware")
        return value.astimezone(timezone.utc)


class ActionQueueResponse(BaseModel):
    """Queued actions and capacity information for a session."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    session_id: UUID
    actions: list[ActionResponse]
    pending_count: int = Field(ge=0)
    capacity: int = Field(gt=0)
