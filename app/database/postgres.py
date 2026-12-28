
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.utils.config import POSTGRES_URL

# Create database engine
engine = create_engine(
    POSTGRES_URL,
    pool_pre_ping=True,
    echo=False
)

# Create session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


def get_db():
    """Provide a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_postgres_connection():
    """Test PostgreSQL connectivity."""
    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            return result.scalar() == 1
    except Exception as error:
        print(f"PostgreSQL connection failed: {error}")
        return False
