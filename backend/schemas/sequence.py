
"""Pydantic schemas for training sequence operations."""

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


SequenceSplit = Literal["train", "validation", "test"]


class SequenceCreate(BaseModel):
    """Schema for creating a training sequence."""

    dataset_id: int = Field(gt=0)
    processing_job_id: int | None = Field(default=None, gt=0)
    sequence_name: str = Field(min_length=1, max_length=255)
    split: SequenceSplit = "train"

    input_frames: list[Any] = Field(min_length=1)
    target_frames: list[Any] = Field(min_length=1)
    actions: list[Any] = Field(min_length=1)

    pose_data: dict[str, Any] | None = None
    frame_count: int = Field(gt=0)


class SequenceResponse(BaseModel):
    """Schema for returning training sequence information."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    dataset_id: int
    processing_job_id: int | None
    sequence_name: str
    split: SequenceSplit
    input_frames: list[Any]
    target_frames: list[Any]
    actions: list[Any]
    pose_data: dict[str, Any] | None
    frame_count: int
    created_at: datetime
