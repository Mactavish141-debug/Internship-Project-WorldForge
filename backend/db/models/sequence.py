
"""Training sequence database model."""

from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db.base import Base


class Sequence(Base):
    """Stores temporal frame sequences and associated actions."""

    __tablename__ = "sequences"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    dataset_id: Mapped[int] = mapped_column(
        ForeignKey("datasets.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    processing_job_id: Mapped[int | None] = mapped_column(
        ForeignKey("processing_jobs.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    sequence_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    split: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="train",
        index=True,
    )

    input_frames: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
    )

    target_frames: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
    )

    actions: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
    )

    pose_data: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True,
    )

    frame_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    dataset = relationship(
        "Dataset",
        back_populates="sequences",
    )

    processing_job = relationship(
        "ProcessingJob",
        back_populates="sequences",
    )

    evaluations = relationship(
        "Evaluation",
        back_populates="sequence",
        cascade="all, delete-orphan",
    )
