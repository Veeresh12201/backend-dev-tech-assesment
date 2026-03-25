import pytest
from fastapi.testclient import TestClient
from main import app
from database import Base, engine, get_db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models.customer import Customer
from datetime import date, datetime

# Using in-memory SQLite DB for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_ingestion_api_error(mocker):
    # Mock the fetch_and_store_customers to raise an error
    mocker.patch('main.fetch_and_store_customers', side_effect=Exception("Failed to ingest"))
    response = client.post("/api/ingest")
    assert response.status_code == 500
    assert response.json()["detail"] == "Failed to ingest"

def test_get_customers_empty():
    response = client.get("/api/customers")
    assert response.status_code == 200
    assert response.json() == []

def test_get_customer_not_found():
    response = client.get("/api/customers/NON_EXISTENT")
    assert response.status_code == 404
    assert response.json()["detail"] == "Customer not found"
