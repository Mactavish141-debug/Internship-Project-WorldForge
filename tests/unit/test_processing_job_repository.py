
"""Unit tests for ProcessingJobRepository."""

import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.db.base import Base
from backend.db.models import Dataset, ProcessingJob
from backend.repositories.processing_job_repository import (
    ProcessingJobRepository,
)


@pytest.fixture
def db_session():
    """Create an isolated in-memory SQLite database."""

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    TestingSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture
def repository(db_session):
    """Provide a ProcessingJobRepository instance."""
    return ProcessingJobRepository(db_session)


@pytest.fixture
def test_dataset(db_session):
    """Create a parent dataset for processing jobs."""

    dataset = Dataset(
        name="Test Processing Dataset",
        source="test",
        description="Dataset for processing job tests",
        storage_path="datasets/processing",
        status="registered",
    )

    db_session.add(dataset)
    db_session.commit()
    db_session.refresh(dataset)

    return dataset


def create_test_job(dataset_id: int) -> ProcessingJob:
    """Create a sample processing job."""

    return ProcessingJob(
        dataset_id=dataset_id,
        job_type="frame_extraction",
        status="pending",
        progress=0,
        input_path="datasets/raw",
        output_path="datasets/processed",
    )


def test_create_processing_job(repository, test_dataset):
    job = repository.create(create_test_job(test_dataset.id))

    assert job.id is not None
    assert job.dataset_id == test_dataset.id
    assert job.status == "pending"
    assert job.progress == 0


def test_get_processing_job_by_id(repository, test_dataset):
    created = repository.create(create_test_job(test_dataset.id))

    retrieved = repository.get_by_id(created.id)

    assert retrieved is not None
    assert retrieved.id == created.id
    assert retrieved.job_type == "frame_extraction"


def test_get_processing_jobs_by_dataset(repository, test_dataset):
    for _ in range(3):
        repository.create(create_test_job(test_dataset.id))

    jobs = repository.get_by_dataset(test_dataset.id)

    assert len(jobs) == 3
    assert all(job.dataset_id == test_dataset.id for job in jobs)


def test_get_all_processing_jobs(repository, test_dataset):
    for _ in range(3):
        repository.create(create_test_job(test_dataset.id))

    jobs = repository.get_all(skip=1, limit=2)

    assert len(jobs) == 2


def test_update_job_to_running(repository, test_dataset):
    job = repository.create(create_test_job(test_dataset.id))

    updated = repository.update_status(
        job,
        status="running",
        progress=40,
    )

    assert updated.status == "running"
    assert updated.progress == 40
    assert updated.started_at is not None


def test_complete_job_sets_progress_to_100(repository, test_dataset):
    job = repository.create(create_test_job(test_dataset.id))

    repository.update_status(
        job,
        status="running",
        progress=50,
    )

    updated = repository.update_status(
        job,
        status="completed",
    )

    assert updated.status == "completed"
    assert updated.progress == 100
    assert updated.completed_at is not None


def test_failed_job_records_error(repository, test_dataset):
    job = repository.create(create_test_job(test_dataset.id))

    updated = repository.update_status(
        job,
        status="failed",
        error_message="Frame extraction failed",
    )

    assert updated.status == "failed"
    assert updated.error_message == "Frame extraction failed"
    assert updated.completed_at is not None


def test_reject_invalid_status(repository, test_dataset):
    job = repository.create(create_test_job(test_dataset.id))

    with pytest.raises(ValueError, match="Invalid processing job status"):
        repository.update_status(job, status="unknown")


@pytest.mark.parametrize("progress", [-1, 101])
def test_reject_invalid_progress(repository, test_dataset, progress):
    job = repository.create(create_test_job(test_dataset.id))

    with pytest.raises(ValueError, match="Progress must be between 0 and 100"):
        repository.update_status(
            job,
            status="running",
            progress=progress,
        )


def test_reject_update_to_terminal_job(repository, test_dataset):
    job = repository.create(create_test_job(test_dataset.id))

    repository.update_status(job, status="completed")

    with pytest.raises(ValueError, match="Cannot update a terminal job"):
        repository.update_status(job, status="running")


def test_delete_processing_job(repository, test_dataset):
    job = repository.create(create_test_job(test_dataset.id))
    job_id = job.id

    repository.delete(job)

    assert repository.get_by_id(job_id) is None
