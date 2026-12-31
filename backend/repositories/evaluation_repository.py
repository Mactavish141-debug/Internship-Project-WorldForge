
"""Repository for model evaluation database operations."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.db.models import Evaluation


class EvaluationRepository:
    """Handles database operations for model evaluations."""

    def __init__(self, db: Session):
        self.db = db

    def create(self, evaluation: Evaluation) -> Evaluation:
        """Create and persist an evaluation result."""
        self.db.add(evaluation)
        self.db.commit()
        self.db.refresh(evaluation)
        return evaluation

    def get_by_id(self, evaluation_id: int) -> Evaluation | None:
        """Retrieve an evaluation by its ID."""
        statement = select(Evaluation).where(
            Evaluation.id == evaluation_id
        )
        return self.db.scalar(statement)

    def get_by_sequence(
        self,
        sequence_id: int,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Evaluation]:
        """Retrieve evaluations belonging to a sequence."""
        statement = (
            select(Evaluation)
            .where(Evaluation.sequence_id == sequence_id)
            .order_by(Evaluation.id)
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(statement).all())

    def get_by_metric(
        self,
        metric_name: str,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Evaluation]:
        """Retrieve evaluations for a specific metric."""
        statement = (
            select(Evaluation)
            .where(Evaluation.metric_name == metric_name)
            .order_by(Evaluation.id)
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(statement).all())

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Evaluation]:
        """Retrieve all evaluation records with pagination."""
        statement = (
            select(Evaluation)
            .order_by(Evaluation.id)
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(statement).all())

    def delete(self, evaluation: Evaluation) -> None:
        """Delete an evaluation record."""
        self.db.delete(evaluation)
        self.db.commit()
