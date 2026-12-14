import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from core.database import Base, get_db
from main import app
from services.auth_service import _active_tokens


@pytest.fixture()
def client():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    _active_tokens.clear()
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()
    _active_tokens.clear()


@pytest.fixture()
def auth_headers(client, monkeypatch):
    monkeypatch.setattr("routers.auth.ADMIN_REGISTRATION_KEY", "test-admin-key")
    response = client.post(
        "/api/auth/register",
        json={
            "username": "warehouse-user",
            "password": "secure-pass-123",
            "role": "warehouse",
        },
        headers={"X-Admin-Key": "test-admin-key"},
    )
    assert response.status_code == 201
    response = client.post(
        "/api/auth/login",
        json={"username": "warehouse-user", "password": "secure-pass-123"},
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}
