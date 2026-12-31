
"""Pydantic schemas for dataset file operations."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DatasetFileCreate(BaseModel):
    """Schema for registering a dataset file."""

    dataset_id: int = Field(gt=0)
    filename: str = Field(min_length=1, max_length=255)
    file_path: str = Field(min_length=1, max_length=1000)
    file_type: str = Field(min_length=1, max_length=50)
    file_size_bytes: int | None = Field(default=None, ge=0)
    checksum: str | None = Field(default=None, max_length=128)


class DatasetFileResponse(BaseModel):
    """Schema for returning dataset file information."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    dataset_id: int
    filename: str
    file_path: str
    file_type: str
    file_size_bytes: int | None
    checksum: str | None
    created_at: datetime
