
"""Tests for SequenceRepository."""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.db.base import Base
from backend.db.models import Dataset, Sequence
from backend.repositories.sequence_repository import SequenceRepository


@pytest.fixture
def db_session():
    """Create an isolated in-memory database for each test."""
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

    session = TestingSessionLocal()

    yield session

    session.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def dataset(db_session):
    """Create a dataset for sequence tests."""
    dataset = Dataset(
        name="Test Warehouse Dataset",
        source="Test Source",
        description="Dataset for sequence repository tests",
        storage_path="data/test_warehouse",
        status="registered",
    )

    db_session.add(dataset)
    db_session.commit()
    db_session.refresh(dataset)

    return dataset


@pytest.fixture
def repository(db_session):
    """Create a SequenceRepository instance."""
    return SequenceRepository(db_session)


def create_sequence(dataset_id, name="sequence_001", split="train"):
    """Create a sample sequence object."""
    return Sequence(
        dataset_id=dataset_id,
        sequence_name=name,
        split=split,
        input_frames=["frame_001.png", "frame_002.png"],
        target_frames=["frame_003.png"],
        actions=["MOVE_FORWARD"],
        pose_data={"x": 1.0, "y": 2.0},
        frame_count=3,
    )


def test_create_sequence(repository, dataset):
    sequence = create_sequence(dataset.id)

    result = repository.create(sequence)

    assert result.id is not None
    assert result.sequence_name == "sequence_001"
    assert result.dataset_id == dataset.id
    assert result.split == "train"
    assert result.input_frames == ["frame_001.png", "frame_002.png"]
    assert result.target_frames == ["frame_003.png"]
    assert result.actions == ["MOVE_FORWARD"]
    assert result.frame_count == 3


def test_get_sequence_by_id(repository, dataset):
    sequence = repository.create(create_sequence(dataset.id))

    result = repository.get_by_id(sequence.id)

    assert result is not None
    assert result.id == sequence.id


def test_get_sequences_by_dataset(repository, dataset):
    repository.create(create_sequence(dataset.id, "sequence_001"))
    repository.create(create_sequence(dataset.id, "sequence_002"))

    result = repository.get_by_dataset(dataset.id)

    assert len(result) == 2
    assert all(item.dataset_id == dataset.id for item in result)


def test_get_sequences_by_split(repository, dataset):
    repository.create(create_sequence(dataset.id, "train_001", "train"))
    repository.create(create_sequence(dataset.id, "val_001", "validation"))
    repository.create(create_sequence(dataset.id, "test_001", "test"))

    result = repository.get_by_split(dataset.id, "validation")

    assert len(result) == 1
    assert result[0].sequence_name == "val_001"
    assert result[0].split == "validation"


def test_get_sequences_by_invalid_split(repository, dataset):
    with pytest.raises(ValueError, match="Invalid dataset split"):
        repository.get_by_split(dataset.id, "testing")


def test_create_sequence_with_invalid_split(repository, dataset):
    sequence = create_sequence(dataset.id, split="testing")

    with pytest.raises(ValueError, match="Invalid dataset split"):
        repository.create(sequence)


def test_get_all_sequences_with_pagination(repository, dataset):
    repository.create(create_sequence(dataset.id, "sequence_001"))
    repository.create(create_sequence(dataset.id, "sequence_002"))
    repository.create(create_sequence(dataset.id, "sequence_003"))

    result = repository.get_all(skip=1, limit=1)

    assert len(result) == 1
    assert result[0].sequence_name == "sequence_002"


def test_delete_sequence(repository, dataset):
    sequence = repository.create(create_sequence(dataset.id))

    repository.delete(sequence)

    assert repository.get_by_id(sequence.id) is None
