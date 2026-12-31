
"""Pydantic schemas for processing job operations."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


ProcessingJobStatus = Literal[
    "pending",
    "running",
    "completed",
    "failed",
    "cancelled",
]


class ProcessingJobCreate(BaseModel):
    """Schema for creating a dataset processing job."""

    dataset_id: int = Field(gt=0)
    job_type: str = Field(min_length=1, max_length=100)
    input_path: str | None = Field(default=None, max_length=1000)
    output_path: str | None = Field(default=None, max_length=1000)


class ProcessingJobStatusUpdate(BaseModel):
    """Schema for updating processing job progress and status."""

    status: ProcessingJobStatus
    progress: int | None = Field(default=None, ge=0, le=100)
    error_message: str | None = None


class ProcessingJobResponse(BaseModel):
    """Schema for returning processing job information."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    dataset_id: int
    job_type: str
    status: ProcessingJobStatus
    progress: int
    input_path: str | None
    output_path: str | None
    error_message: str | None
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime
