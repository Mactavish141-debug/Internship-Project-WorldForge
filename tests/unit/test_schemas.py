
"""Tests for WorldForge Pydantic schemas."""

import pytest
from pydantic import ValidationError

from backend.schemas import (
    DatasetCreate,
    DatasetUpdate,
    DatasetFileCreate,
    ProcessingJobCreate,
    ProcessingJobStatusUpdate,
    SequenceCreate,
    EvaluationCreate,
)


# --------------------------------------------------
# Dataset schema tests
# --------------------------------------------------

def test_dataset_create_valid():
    dataset = DatasetCreate(
        name="Warehouse Dataset",
        source="TartanAir",
    )

    assert dataset.name == "Warehouse Dataset"
    assert dataset.source == "TartanAir"


def test_dataset_create_rejects_empty_name():
    with pytest.raises(ValidationError):
        DatasetCreate(name="", source="TartanAir")


def test_dataset_update_supports_partial_updates():
    dataset = DatasetUpdate(description="Updated description")

    assert dataset.description == "Updated description"
    assert dataset.name is None


# --------------------------------------------------
# Dataset file schema tests
# --------------------------------------------------

def test_dataset_file_create_valid():
    dataset_file = DatasetFileCreate(
        dataset_id=1,
        filename="frame_001.png",
        file_path="data/warehouse/frame_001.png",
        file_type="image/png",
        file_size_bytes=204800,
    )

    assert dataset_file.dataset_id == 1
    assert dataset_file.filename == "frame_001.png"


def test_dataset_file_rejects_negative_size():
    with pytest.raises(ValidationError):
        DatasetFileCreate(
            dataset_id=1,
            filename="frame.png",
            file_path="data/frame.png",
            file_type="image/png",
            file_size_bytes=-100,
        )


# --------------------------------------------------
# Processing job schema tests
# --------------------------------------------------

def test_processing_job_create_valid():
    job = ProcessingJobCreate(
        dataset_id=1,
        job_type="frame_extraction",
        input_path="data/raw",
        output_path="data/processed",
    )

    assert job.job_type == "frame_extraction"


def test_processing_job_rejects_invalid_status():
    with pytest.raises(ValidationError):
        ProcessingJobStatusUpdate(
            status="unknown",
            progress=50,
        )


def test_processing_job_rejects_invalid_progress():
    with pytest.raises(ValidationError):
        ProcessingJobStatusUpdate(
            status="running",
            progress=150,
        )


# --------------------------------------------------
# Sequence schema tests
# --------------------------------------------------

def test_sequence_create_valid():
    sequence = SequenceCreate(
        dataset_id=1,
        sequence_name="warehouse_sequence_001",
        split="train",
        input_frames=["frame_001.png", "frame_002.png"],
        target_frames=["frame_003.png"],
        actions=["MOVE_FORWARD", "TURN_LEFT"],
        frame_count=3,
    )

    assert sequence.split == "train"
    assert len(sequence.input_frames) == 2


def test_sequence_rejects_invalid_split():
    with pytest.raises(ValidationError):
        SequenceCreate(
            dataset_id=1,
            sequence_name="invalid_sequence",
            split="testing",
            input_frames=["frame_001.png"],
            target_frames=["frame_002.png"],
            actions=["MOVE_FORWARD"],
            frame_count=2,
        )


# --------------------------------------------------
# Evaluation schema tests
# --------------------------------------------------

def test_evaluation_create_valid():
    evaluation = EvaluationCreate(
        sequence_id=1,
        metric_name="SSIM",
        metric_value=0.92,
    )

    assert evaluation.metric_name == "SSIM"
    assert evaluation.metric_value == 0.92


def test_evaluation_rejects_nan():
    with pytest.raises(ValidationError):
        EvaluationCreate(
            sequence_id=1,
            metric_name="SSIM",
            metric_value=float("nan"),
        )
