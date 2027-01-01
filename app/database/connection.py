from pathlib import Path

from sqlalchemy import URL, create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


# Get the main project directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Store the SQLite database in the project root
DATABASE_PATH = BASE_DIR / "ojavoice.db"

# Configure the database URL
DATABASE_URL = URL.create(
    drivername="sqlite",
    database=str(DATABASE_PATH)
)

# Create the database engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)


# Base class for database models
class Base(DeclarativeBase):
    pass


# Create database sessions
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)
