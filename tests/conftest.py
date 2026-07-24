"""Shared pytest fixtures: an isolated in-memory DB and a TestClient."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import create_app
from app.services.ingestion import MockFlyerProvider
from app.services.pipeline import run_providers


@pytest.fixture
def db_session() -> Iterator[Session]:
    # In-memory SQLite shared across connections via StaticPool.
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        future=True,
    )
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, future=True)
    session = TestingSession()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(db_session: Session) -> Iterator[TestClient]:
    app = create_app()
    app.dependency_overrides[get_db] = lambda: db_session
    # Instantiate without the context manager so the lifespan (which would call
    # init_db against the real engine) does not run — the fixture already built
    # the schema on the in-memory test engine.
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def seeded_db(db_session: Session) -> Session:
    run_providers(db_session, [MockFlyerProvider()], city="test-city")
    return db_session
