
"""Repository for dataset file database operations."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.db.models import DatasetFile


class DatasetFileRepository:
    """Handles database operations for dataset files."""

    def __init__(self, db: Session):
        self.db = db

    def create(self, dataset_file: DatasetFile) -> DatasetFile:
        """Register and persist a dataset file."""
        self.db.add(dataset_file)
        self.db.commit()
        self.db.refresh(dataset_file)
        return dataset_file

    def get_by_id(self, file_id: int) -> DatasetFile | None:
        """Retrieve a dataset file by its ID."""
        statement = select(DatasetFile).where(
            DatasetFile.id == file_id
        )
        return self.db.scalar(statement)

    def get_by_dataset(
        self,
        dataset_id: int,
        skip: int = 0,
        limit: int = 100,
    ) -> list[DatasetFile]:
        """Retrieve files belonging to a specific dataset."""
        statement = (
            select(DatasetFile)
            .where(DatasetFile.dataset_id == dataset_id)
            .order_by(DatasetFile.id)
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(statement).all())

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
    ) -> list[DatasetFile]:
        """Retrieve all dataset files with pagination."""
        statement = (
            select(DatasetFile)
            .order_by(DatasetFile.id)
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(statement).all())

    def delete(self, dataset_file: DatasetFile) -> None:
        """Delete a dataset file record."""
        self.db.delete(dataset_file)
        self.db.commit()
