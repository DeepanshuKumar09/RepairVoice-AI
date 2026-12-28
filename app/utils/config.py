
import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy.engine import URL

# Project root
BASE_DIR = Path(__file__).resolve().parents[2]

# Load environment variables
load_dotenv(BASE_DIR / ".env")

# Application
APP_ENV = os.getenv("APP_ENV", "development")

# PostgreSQL
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", "5433"))
POSTGRES_DB = os.getenv("POSTGRES_DB", "repairvoice_db")
POSTGRES_USER = os.getenv("POSTGRES_USER", "postgres")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")

# Build PostgreSQL connection URL safely
POSTGRES_URL = URL.create(
    drivername="postgresql+psycopg2",
    username=POSTGRES_USER,
    password=POSTGRES_PASSWORD,
    host=POSTGRES_HOST,
    port=POSTGRES_PORT,
    database=POSTGRES_DB
)

# MongoDB
MONGO_URI = os.getenv(
    "MONGO_URI", "mongodb://localhost:27017/"
)
MONGO_DATABASE = os.getenv("MONGO_DB", "repairvoice_ai")

# Gemini
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

# LangSmith
LANGSMITH_TRACING = os.getenv(
    "LANGSMITH_TRACING", "false"
).lower() == "true"

LANGSMITH_API_KEY = os.getenv("LANGSMITH_API_KEY")
LANGSMITH_PROJECT = os.getenv(
    "LANGSMITH_PROJECT", "repairvoice-ai"
)


def validate_config():
    """Validate essential configuration."""

    missing = []

    if not POSTGRES_PASSWORD:
        missing.append("POSTGRES_PASSWORD")

    if not GOOGLE_API_KEY:
        missing.append("GOOGLE_API_KEY")

    if not MONGO_URI:
        missing.append("MONGO_URI")

    if missing:
        raise ValueError(
            f"Missing environment variables: {', '.join(missing)}"
        )

    return True
