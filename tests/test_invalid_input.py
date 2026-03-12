"""
Test: Invalid Input — missing required fields should fail gracefully.
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.database.db import engine
from app.database.models import Base


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


client = TestClient(app)


def test_missing_salary():
    """Request without 'salary' should fail validation."""
    payload = {
        "request_id": "REQ-INVALID-001",
        "workflow_type": "loan_approval",
        "data": {
            "credit_score": 720,
            # salary is missing
        },
    }

    response = client.post("/workflow/start", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "FAILED"
    assert "salary" in body["message"]


def test_missing_credit_score():
    """Request without 'credit_score' should fail validation."""
    payload = {
        "request_id": "REQ-INVALID-002",
        "workflow_type": "loan_approval",
        "data": {
            "salary": 50000,
            # credit_score is missing
        },
    }

    response = client.post("/workflow/start", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "FAILED"
    assert "credit_score" in body["message"]


def test_empty_data():
    """Request with empty data dict should fail validation."""
    payload = {
        "request_id": "REQ-INVALID-003",
        "workflow_type": "loan_approval",
        "data": {},
    }

    response = client.post("/workflow/start", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "FAILED"


def test_unknown_workflow_type():
    """Request with an unknown workflow type should fail."""
    payload = {
        "request_id": "REQ-INVALID-004",
        "workflow_type": "nonexistent_workflow",
        "data": {"salary": 50000},
    }

    response = client.post("/workflow/start", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "FAILED"
    assert "Unknown workflow type" in body["message"]


def test_missing_request_body_fields():
    """Pydantic should reject a request missing required top-level fields."""
    payload = {
        "data": {"salary": 50000},
        # request_id and workflow_type are missing
    }

    response = client.post("/workflow/start", json=payload)
    assert response.status_code == 422  # Pydantic validation error
