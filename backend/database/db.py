from sqlmodel import create_engine, Session
from config import settings


# Create the database engine
# For PostgreSQL/Neon, we don't need the SQLite-specific connect_args
if settings.DATABASE_URL.startswith("sqlite"):
    engine = create_engine(
        settings.DATABASE_URL,
        echo=False,  # Set to True for SQL debugging
        connect_args={"check_same_thread": False}  # Needed for SQLite
    )
else:
    # For PostgreSQL/Neon
    engine = create_engine(
        settings.DATABASE_URL,
        echo=False,  # Set to True for SQL debugging
        pool_size=5,
        max_overflow=10,
        pool_pre_ping=True,
        pool_recycle=300
    )


def get_session():
    """Dependency to get database session."""
    with Session(engine) as session:
        yield session