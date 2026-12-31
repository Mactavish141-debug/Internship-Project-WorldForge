
"""Unit tests for DatasetRepository."""

import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.db.base import Base
from backend.db.models import Dataset
from backend.repositories.dataset_repository import DatasetRepository


@pytest.fixture
def db_session():
    """Create an isolated in-memory SQLite database for testing."""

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
    """Provide a DatasetRepository instance."""
    return DatasetRepository(db_session)


def create_test_dataset(
    name: str = "Test Warehouse Dataset",
) -> Dataset:
    """Create a sample dataset object."""
    return Dataset(
        name=name,
        source="test",
        description="Dataset created for unit testing",
        storage_path="datasets/test",
        status="registered",
    )


def test_create_dataset(repository):
    dataset = repository.create(create_test_dataset())

    assert dataset.id is not None
    assert dataset.name == "Test Warehouse Dataset"
    assert dataset.source == "test"


def test_get_dataset_by_id(repository):
    created = repository.create(create_test_dataset())

    retrieved = repository.get_by_id(created.id)

    assert retrieved is not None
    assert retrieved.id == created.id


def test_get_dataset_by_name(repository):
    repository.create(create_test_dataset())

    retrieved = repository.get_by_name("Test Warehouse Dataset")

    assert retrieved is not None
    assert retrieved.source == "test"


def test_get_all_datasets_with_pagination(repository):
    for index in range(5):
        repository.create(
            create_test_dataset(f"Dataset {index}")
        )

    datasets = repository.get_all(skip=1, limit=2)

    assert len(datasets) == 2
    assert datasets[0].name == "Dataset 1"
    assert datasets[1].name == "Dataset 2"


def test_update_dataset(repository):
    dataset = repository.create(create_test_dataset())

    updated = repository.update(
        dataset,
        name="Updated Warehouse Dataset",
        status="processed",
    )

    assert updated.name == "Updated Warehouse Dataset"
    assert updated.status == "processed"


def test_update_rejects_unsupported_fields(repository):
    dataset = repository.create(create_test_dataset())

    with pytest.raises(ValueError, match="Unsupported dataset fields"):
        repository.update(dataset, id=100)


def test_delete_dataset(repository):
    dataset = repository.create(create_test_dataset())
    dataset_id = dataset.id

    repository.delete(dataset)

    assert repository.get_by_id(dataset_id) is None
