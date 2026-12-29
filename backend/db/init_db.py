"""Initialize the WorldForge database."""

from backend.db.base import Base
from backend.db.models import (
    Dataset,
    DatasetFile,
    Evaluation,
    ProcessingJob,
    Sequence,
)
from backend.db.session import engine


def init_db() -> None:
    """Create all registered database tables."""

    Base.metadata.create_all(bind=engine)

    print("WorldForge database initialized successfully!")
    print("Created tables:")

    for table_name in Base.metadata.tables:
        print(f"- {table_name}")


if __name__ == "__main__":
    init_db()