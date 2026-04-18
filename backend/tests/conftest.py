import os

os.environ["DATABASE_URL"] = "sqlite://"
os.environ["SECRET_KEY"] = "test-secret"
os.environ["SEED_DEMO_DATA"] = "false"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.dependencies import get_db
from app.core.security import get_password_hash
from app.db.base import Base
from app.main import app
from app.models.enums import DepartmentEnum, RoleEnum
from app.models.user import User

engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


@pytest.fixture(autouse=True)
def setup_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    users = [
        User(name="Meister Schloss", username="meister", email="meister@test.local", password_hash=get_password_hash("pass123"), role=RoleEnum.MEISTER, department=DepartmentEnum.SCHLOSSEREI, is_active=True),
        User(name="Leiter Schloss", username="leiter", email="leiter@test.local", password_hash=get_password_hash("pass123"), role=RoleEnum.WERKSTATTLEITER, department=DepartmentEnum.SCHLOSSEREI, is_active=True),
        User(name="Mitarbeiter Schloss", username="mitarbeiter", email="mitarbeiter@test.local", password_hash=get_password_hash("pass123"), role=RoleEnum.MITARBEITENDE, department=DepartmentEnum.SCHLOSSEREI, is_active=True),
        User(name="Bereich Schloss", username="bereich", email="bereich@test.local", password_hash=get_password_hash("pass123"), role=RoleEnum.BEREICHSLEITER, department=DepartmentEnum.SCHLOSSEREI, is_active=True),
        User(name="Elektro Mitarbeiter", username="elektro", email="elektro@test.local", password_hash=get_password_hash("pass123"), role=RoleEnum.MITARBEITENDE, department=DepartmentEnum.ELEKTROWERKSTATT, is_active=True),
    ]
    db.add_all(users)
    db.commit()
    db.close()
    yield
    Base.metadata.drop_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture()
def client():
    return TestClient(app)


def login(client: TestClient, username: str, password: str = "pass123") -> str:
    response = client.post("/api/auth/login", json={"username": username, "password": password})
    assert response.status_code == 200
    return response.json()["access_token"]
