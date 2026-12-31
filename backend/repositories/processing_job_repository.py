
"""Repository for dataset processing job operations."""

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.db.models import ProcessingJob


class ProcessingJobRepository:
    """Handles database operations for processing jobs."""

    VALID_STATUSES = {
        "pending",
        "running",
        "completed",
        "failed",
        "cancelled",
    }

    def __init__(self, db: Session):
        self.db = db

    def create(self, job: ProcessingJob) -> ProcessingJob:
        """Create and persist a processing job."""
        self.db.add(job)
        self.db.commit()
        self.db.refresh(job)
        return job

    def get_by_id(self, job_id: int) -> ProcessingJob | None:
        """Retrieve a processing job by its ID."""
        statement = select(ProcessingJob).where(
            ProcessingJob.id == job_id
        )
        return self.db.scalar(statement)

    def get_by_dataset(
        self,
        dataset_id: int,
        skip: int = 0,
        limit: int = 100,
    ) -> list[ProcessingJob]:
        """Retrieve processing jobs belonging to a dataset."""
        statement = (
            select(ProcessingJob)
            .where(ProcessingJob.dataset_id == dataset_id)
            .order_by(ProcessingJob.id)
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(statement).all())

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
    ) -> list[ProcessingJob]:
        """Retrieve all processing jobs with pagination."""
        statement = (
            select(ProcessingJob)
            .order_by(ProcessingJob.id)
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(statement).all())

    def update_status(
        self,
        job: ProcessingJob,
        status: str,
        progress: int | None = None,
        error_message: str | None = None,
    ) -> ProcessingJob:
        """Update job status, progress and error information."""

        if status not in self.VALID_STATUSES:
            raise ValueError(f"Invalid processing job status: {status}")

        if progress is not None and not 0 <= progress <= 100:
            raise ValueError("Progress must be between 0 and 100")

        if job.status in {"completed", "failed", "cancelled"}:
            raise ValueError(
                f"Cannot update a terminal job with status: {job.status}"
            )

        if status == "completed":
            progress = 100

        now = datetime.now(timezone.utc)

        if status == "running" and job.started_at is None:
            job.started_at = now

        if status in {"completed", "failed", "cancelled"}:
            job.completed_at = now

        job.status = status

        if progress is not None:
            job.progress = progress

        if error_message is not None:
            job.error_message = error_message

        self.db.commit()
        self.db.refresh(job)

        return job

    def delete(self, job: ProcessingJob) -> None:
        """Delete a processing job record."""
        self.db.delete(job)
        self.db.commit()
