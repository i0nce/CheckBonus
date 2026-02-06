import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.db.session import engine
from app.db.session import SessionLocal
from app.main import app
from app.models.base import Base


@pytest.fixture(autouse=True)
def reset_db() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture
def client() -> TestClient:
    settings.scheduler_enabled = False
    return TestClient(app)


@pytest.fixture
def db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
