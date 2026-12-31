
"""Pydantic schemas for dataset API operations."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DatasetCreate(BaseModel):
    """Schema for registering a new dataset."""

    name: str = Field(min_length=1, max_length=150)
    source: str = Field(min_length=1, max_length=100)
    description: str | None = None
    storage_path: str | None = Field(default=None, max_length=500)



class DatasetUpdate(BaseModel):
    """Schema for updating an existing dataset."""

    name: str | None = Field(default=None, min_length=1, max_length=150)
    source: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = None
    storage_path: str | None = Field(default=None, max_length=500)
    status: str | None = Field(default=None, max_length=30)



class DatasetResponse(BaseModel):
    """Schema for returning dataset information."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    source: str
    description: str | None
    storage_path: str | None
    status: str
    created_at: datetime
    updated_at: datetime
