"""
Test: Rule Change — modifying rules_config.json changes system behavior.

Demonstrates that the platform is truly configurable — changing the
rule threshold causes a previously-approved request to be rejected.
"""

import json
import os
import tempfile
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.database.db import engine
from app.database.models import Base
from app.engine.workflow_engine import run_workflow
from app.database.db import SessionLocal


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


client = TestClient(app)


def test_rule_change_affects_decision():
    """
    1. With default rules (salary > 30000), salary=40000 → APPROVED.
    2. After changing rule to salary > 50000, salary=40000 → REJECTED.

    This proves the system is driven by configuration, not hardcoded logic.
    """
    # Step 1: Default rules — salary=40000 should pass
    payload1 = {
        "request_id": "REQ-RULE-001",
        "workflow_type": "loan_approval",
        "data": {"salary": 40000, "credit_score": 700},
    }
    response1 = client.post("/workflow/start", json=payload1)
    assert response1.json()["status"] == "APPROVED"

    # Step 2: Create a temporary rules config with stricter threshold
    stricter_rules = {
        "rules": [
            {"name": "salary_check", "condition": "salary > 50000"},
            {"name": "credit_check", "condition": "credit_score > 650"},
        ]
    }

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", delete=False
    ) as tmp:
        json.dump(stricter_rules, tmp)
        tmp_path = tmp.name

    try:
        # Step 3: Run workflow with the stricter rules
        db = SessionLocal()
        result = run_workflow(
            request_id="REQ-RULE-002",
            workflow_type="loan_approval",
            data={"salary": 40000, "credit_score": 700},
            db=db,
            rules_config_path=tmp_path,
        )
        db.close()

        # salary=40000 is now < 50000 threshold → REJECTED
        assert result["status"] == "REJECTED"
        assert result["rules_triggered"]["salary_check"] == "FAIL"
        assert result["rules_triggered"]["credit_check"] == "PASS"
    finally:
        os.unlink(tmp_path)


def test_adding_new_rule():
    """
    Adding a new rule (e.g., age_check) to the config should
    cause the engine to evaluate it alongside existing rules.
    """
    new_rules = {
        "rules": [
            {"name": "salary_check", "condition": "salary > 30000"},
            {"name": "credit_check", "condition": "credit_score > 650"},
            {"name": "age_check", "condition": "age >= 18"},
        ]
    }

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", delete=False
    ) as tmp:
        json.dump(new_rules, tmp)
        tmp_path = tmp.name

    try:
        db = SessionLocal()
        result = run_workflow(
            request_id="REQ-RULE-003",
            workflow_type="loan_approval",
            data={"salary": 50000, "credit_score": 720, "age": 16},
            db=db,
            rules_config_path=tmp_path,
        )
        db.close()

        # age=16 < 18 → age_check FAIL → REJECTED
        assert result["status"] == "REJECTED"
        assert result["rules_triggered"]["age_check"] == "FAIL"
    finally:
        os.unlink(tmp_path)
