
"""Unit tests for DatasetFileRepository."""

import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.db.base import Base
from backend.db.models import Dataset, DatasetFile
from backend.repositories.dataset_file_repository import (
    DatasetFileRepository,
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
    """Provide a DatasetFileRepository instance."""
    return DatasetFileRepository(db_session)


@pytest.fixture
def test_dataset(db_session):
    """Create a parent dataset for file records."""

    dataset = Dataset(
        name="Test Warehouse Dataset",
        source="test",
        description="Dataset for file repository tests",
        storage_path="datasets/test",
        status="registered",
    )

    db_session.add(dataset)
    db_session.commit()
    db_session.refresh(dataset)

    return dataset


def create_test_file(dataset_id: int, filename: str) -> DatasetFile:
    """Create a sample dataset file object."""

    return DatasetFile(
        dataset_id=dataset_id,
        filename=filename,
        file_path=f"datasets/test/{filename}",
        file_type="image",
        file_size_bytes=1024,
        checksum="test-checksum",
    )


def test_create_dataset_file(repository, test_dataset):
    dataset_file = repository.create(
        create_test_file(test_dataset.id, "frame_001.png")
    )

    assert dataset_file.id is not None
    assert dataset_file.dataset_id == test_dataset.id
    assert dataset_file.filename == "frame_001.png"


def test_get_dataset_file_by_id(repository, test_dataset):
    created = repository.create(
        create_test_file(test_dataset.id, "frame_001.png")
    )

    retrieved = repository.get_by_id(created.id)

    assert retrieved is not None
    assert retrieved.id == created.id
    assert retrieved.filename == "frame_001.png"


def test_get_files_by_dataset(repository, test_dataset):
    for index in range(3):
        repository.create(
            create_test_file(
                test_dataset.id,
                f"frame_{index:03d}.png",
            )
        )

    files = repository.get_by_dataset(test_dataset.id)

    assert len(files) == 3
    assert all(
        dataset_file.dataset_id == test_dataset.id
        for dataset_file in files
    )


def test_get_files_by_dataset_with_pagination(repository, test_dataset):
    for index in range(5):
        repository.create(
            create_test_file(
                test_dataset.id,
                f"frame_{index:03d}.png",
            )
        )

    files = repository.get_by_dataset(
        test_dataset.id,
        skip=1,
        limit=2,
    )

    assert len(files) == 2
    assert files[0].filename == "frame_001.png"
    assert files[1].filename == "frame_002.png"


def test_get_all_dataset_files(repository, test_dataset):
    for index in range(3):
        repository.create(
            create_test_file(
                test_dataset.id,
                f"frame_{index:03d}.png",
            )
        )

    files = repository.get_all()

    assert len(files) == 3


def test_delete_dataset_file(repository, test_dataset):
    dataset_file = repository.create(
        create_test_file(test_dataset.id, "frame_001.png")
    )

    file_id = dataset_file.id

    repository.delete(dataset_file)

    assert repository.get_by_id(file_id) is None
