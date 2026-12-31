
"""Pydantic schemas for model evaluation operations."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class EvaluationCreate(BaseModel):
    """Schema for recording a model evaluation result."""

    sequence_id: int = Field(gt=0)
    metric_name: str = Field(min_length=1, max_length=100)
    metric_value: float = Field(allow_inf_nan=False)
    evaluation_type: str = Field(
        default="image",
        min_length=1,
        max_length=50,
    )
    details: dict[str, Any] | None = None


class EvaluationResponse(BaseModel):
    """Schema for returning evaluation information."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    sequence_id: int
    metric_name: str
    metric_value: float
    evaluation_type: str
    details: dict[str, Any] | None
    created_at: datetime
