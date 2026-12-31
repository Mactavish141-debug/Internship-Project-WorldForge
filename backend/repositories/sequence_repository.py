
"""Repository for training sequence database operations."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.db.models import Sequence


class SequenceRepository:
    """Handles database operations for training sequences."""

    VALID_SPLITS = {"train", "validation", "test"}

    def __init__(self, db: Session):
        self.db = db

    def create(self, sequence: Sequence) -> Sequence:
        """Create and persist a training sequence."""
        if sequence.split not in self.VALID_SPLITS:
            raise ValueError(f"Invalid dataset split: {sequence.split}")

        self.db.add(sequence)
        self.db.commit()
        self.db.refresh(sequence)
        return sequence

    def get_by_id(self, sequence_id: int) -> Sequence | None:
        """Retrieve a sequence by its ID."""
        statement = select(Sequence).where(
            Sequence.id == sequence_id
        )
        return self.db.scalar(statement)

    def get_by_dataset(
        self,
        dataset_id: int,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Sequence]:
        """Retrieve sequences belonging to a dataset."""
        statement = (
            select(Sequence)
            .where(Sequence.dataset_id == dataset_id)
            .order_by(Sequence.id)
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(statement).all())

    def get_by_split(
        self,
        dataset_id: int,
        split: str,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Sequence]:
        """Retrieve sequences belonging to a dataset split."""
        if split not in self.VALID_SPLITS:
            raise ValueError(f"Invalid dataset split: {split}")

        statement = (
            select(Sequence)
            .where(
                Sequence.dataset_id == dataset_id,
                Sequence.split == split,
            )
            .order_by(Sequence.id)
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(statement).all())

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Sequence]:
        """Retrieve all sequences with pagination."""
        statement = (
            select(Sequence)
            .order_by(Sequence.id)
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(statement).all())

    def delete(self, sequence: Sequence) -> None:
        """Delete a training sequence."""
        self.db.delete(sequence)
        self.db.commit()
