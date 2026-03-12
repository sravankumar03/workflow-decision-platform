"""
Test: Duplicate Request — same request_id twice returns cached result.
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


def test_duplicate_request_returns_cached():
    """
    Sending the same request_id twice should return the same result
    from cache (idempotency) instead of re-processing.
    """
    payload = {
        "request_id": "REQ-DUP-001",
        "workflow_type": "loan_approval",
        "data": {
            "salary": 50000,
            "credit_score": 720,
        },
    }

    # First request
    response1 = client.post("/workflow/start", json=payload)
    assert response1.status_code == 200
    body1 = response1.json()
    assert body1["status"] == "APPROVED"

    # Second request — same request_id
    response2 = client.post("/workflow/start", json=payload)
    assert response2.status_code == 200
    body2 = response2.json()

    # Should return the same cached result
    assert body2["status"] == body1["status"]
    assert body2["request_id"] == body1["request_id"]


def test_duplicate_with_different_data():
    """
    Even if the data changes, the same request_id should return
    the original cached result (idempotency guarantee).
    """
    payload1 = {
        "request_id": "REQ-DUP-002",
        "workflow_type": "loan_approval",
        "data": {"salary": 50000, "credit_score": 720},
    }
    payload2 = {
        "request_id": "REQ-DUP-002",
        "workflow_type": "loan_approval",
        "data": {"salary": 10000, "credit_score": 300},  # would normally be REJECTED
    }

    response1 = client.post("/workflow/start", json=payload1)
    body1 = response1.json()
    assert body1["status"] == "APPROVED"

    response2 = client.post("/workflow/start", json=payload2)
    body2 = response2.json()

    # Idempotency: returns the original APPROVED result
    assert body2["status"] == "APPROVED"
