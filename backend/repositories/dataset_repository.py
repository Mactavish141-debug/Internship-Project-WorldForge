
"""Repository for dataset database operations."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.db.models import Dataset


class DatasetRepository:
    """Handles CRUD operations for datasets."""

    def __init__(self, db: Session):
        self.db = db

    def create(self, dataset: Dataset) -> Dataset:
        """Create and persist a dataset."""
        self.db.add(dataset)
        self.db.commit()
        self.db.refresh(dataset)
        return dataset

    def get_by_id(self, dataset_id: int) -> Dataset | None:
        """Retrieve a dataset by its ID."""
        statement = select(Dataset).where(Dataset.id == dataset_id)
        return self.db.scalar(statement)

    def get_by_name(self, name: str) -> Dataset | None:
        """Retrieve a dataset by its unique name."""
        statement = select(Dataset).where(Dataset.name == name)
        return self.db.scalar(statement)

    def get_all(self, skip: int = 0, limit: int = 100) -> list[Dataset]:
        """Retrieve datasets with pagination."""
        statement = (
            select(Dataset)
            .order_by(Dataset.id)
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(statement).all())

    def update(self, dataset: Dataset, **updates) -> Dataset:
        """Update permitted dataset fields."""
        allowed_fields = {"name", "source", "description", "storage_path", "status"}

        invalid_fields = set(updates) - allowed_fields
        if invalid_fields:
            raise ValueError(
                f"Unsupported dataset fields: {', '.join(sorted(invalid_fields))}"
            )

        for field, value in updates.items():
            setattr(dataset, field, value)

        self.db.commit()
        self.db.refresh(dataset)
        return dataset

    def delete(self, dataset: Dataset) -> None:
        """Delete a dataset."""
        self.db.delete(dataset)
        self.db.commit()
