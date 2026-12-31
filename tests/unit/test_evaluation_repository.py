
"""Tests for EvaluationRepository."""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.db.base import Base
from backend.db.models import Dataset, Evaluation, Sequence
from backend.repositories.evaluation_repository import EvaluationRepository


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
def sequence(db_session):
    """Create a dataset and sequence for evaluation tests."""
    dataset = Dataset(
        name="Evaluation Test Dataset",
        source="Test Source",
        description="Dataset for evaluation tests",
        storage_path="data/evaluation_test",
        status="registered",
    )

    db_session.add(dataset)
    db_session.commit()
    db_session.refresh(dataset)

    sequence = Sequence(
        dataset_id=dataset.id,
        sequence_name="evaluation_sequence_001",
        split="test",
        input_frames=["frame_001.png", "frame_002.png"],
        target_frames=["frame_003.png"],
        actions=["MOVE_FORWARD"],
        pose_data={"x": 1.0, "y": 2.0},
        frame_count=3,
    )

    db_session.add(sequence)
    db_session.commit()
    db_session.refresh(sequence)

    return sequence


@pytest.fixture
def repository(db_session):
    """Create an EvaluationRepository instance."""
    return EvaluationRepository(db_session)


def create_evaluation(sequence_id, metric_name="PSNR", metric_value=28.5):
    """Create a sample evaluation object."""
    return Evaluation(
        sequence_id=sequence_id,
        metric_name=metric_name,
        metric_value=metric_value,
        evaluation_type="image",
        details={"model": "WorldForge", "frame": 3},
    )


def test_create_evaluation(repository, sequence):
    evaluation = create_evaluation(sequence.id)

    result = repository.create(evaluation)

    assert result.id is not None
    assert result.sequence_id == sequence.id
    assert result.metric_name == "PSNR"
    assert result.metric_value == 28.5
    assert result.evaluation_type == "image"


def test_get_evaluation_by_id(repository, sequence):
    evaluation = repository.create(
        create_evaluation(sequence.id)
    )

    result = repository.get_by_id(evaluation.id)

    assert result is not None
    assert result.id == evaluation.id


def test_get_evaluations_by_sequence(repository, sequence):
    repository.create(create_evaluation(sequence.id, "PSNR", 28.5))
    repository.create(create_evaluation(sequence.id, "SSIM", 0.92))

    result = repository.get_by_sequence(sequence.id)

    assert len(result) == 2
    assert all(item.sequence_id == sequence.id for item in result)


def test_get_evaluations_by_metric(repository, sequence):
    repository.create(create_evaluation(sequence.id, "PSNR", 28.5))
    repository.create(create_evaluation(sequence.id, "SSIM", 0.92))
    repository.create(create_evaluation(sequence.id, "PSNR", 30.1))

    result = repository.get_by_metric("PSNR")

    assert len(result) == 2
    assert all(item.metric_name == "PSNR" for item in result)


def test_get_evaluations_by_metric_with_pagination(repository, sequence):
    repository.create(create_evaluation(sequence.id, "PSNR", 28.5))
    repository.create(create_evaluation(sequence.id, "PSNR", 29.0))
    repository.create(create_evaluation(sequence.id, "PSNR", 30.1))

    result = repository.get_by_metric("PSNR", skip=1, limit=1)

    assert len(result) == 1
    assert result[0].metric_value == 29.0


def test_get_all_evaluations_with_pagination(repository, sequence):
    repository.create(create_evaluation(sequence.id, "PSNR", 28.5))
    repository.create(create_evaluation(sequence.id, "SSIM", 0.92))
    repository.create(create_evaluation(sequence.id, "LPIPS", 0.12))

    result = repository.get_all(skip=1, limit=1)

    assert len(result) == 1
    assert result[0].metric_name == "SSIM"


def test_delete_evaluation(repository, sequence):
    evaluation = repository.create(
        create_evaluation(sequence.id)
    )

    repository.delete(evaluation)

    assert repository.get_by_id(evaluation.id) is None


def test_get_evaluation_by_unknown_id(repository):
    result = repository.get_by_id(999)

    assert result is None
