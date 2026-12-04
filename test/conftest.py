
import os

import pytest
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.database import Base, get_db
from app.main import app
from app import models


# Load database URLs from .env
load_dotenv()

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")
DATABASE_URL = os.getenv("DATABASE_URL")

# Safety checks
if not TEST_DATABASE_URL:
    raise RuntimeError("TEST_DATABASE_URL is missing from .env")

if TEST_DATABASE_URL == DATABASE_URL:
    raise RuntimeError("Tests cannot use the development database")

if "shift_management_test" not in TEST_DATABASE_URL:
    raise RuntimeError("Incorrect test database URL")

test_db_url = TEST_DATABASE_URL.replace(
    "postgresql://",
    "postgresql+psycopg2://",
    1
)

# Connect to PostgreSQL test database
test_engine = create_engine(
    TEST_DATABASE_URL,
    pool_pre_ping=True
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)


@pytest.fixture
def client():
    # Create tables if they do not exist
    Base.metadata.create_all(bind=test_engine)

    # Clear old test records before each test
    with test_engine.begin() as connection:
        for table in reversed(Base.metadata.sorted_tables):
            connection.execute(table.delete())

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()