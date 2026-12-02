"""Shared fixtures: TestClient + Postgres de prueba."""

import os
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.main import app

TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+psycopg://mesa:mesa@localhost:5432/mesa_test",
)


@pytest.fixture(scope="session")
def engine():
    """SQLAlchemy engine apuntando a Postgres de prueba."""
    return create_engine(TEST_DATABASE_URL, pool_pre_ping=True)


@pytest.fixture
def db_session(engine) -> Generator[Session, None, None]:
    """Sesión por test contra Postgres de prueba."""
    SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    """HTTP client contra la app FastAPI."""
    with TestClient(app) as test_client:
        yield test_client
