"""
Workflow Engine — orchestrates the end-to-end workflow stages.

Flow:
    1. RECEIVED  — request accepted
    2. VALIDATING — validate input data
    3. RULE_EVALUATION — evaluate business rules
    4. Decision — APPROVED / REJECTED / MANUAL_REVIEW
    5. Save state & audit trail

This is the central coordinator that ties together the rule engine,
decision engine, state manager, audit logger, and dependency service.
"""

import json
import os
from typing import Dict, Any, Optional

from sqlalchemy.orm import Session

from app.engine.rule_engine import evaluate_rules
from app.engine.decision_engine import make_decision
from app.services.state_manager import update_state
from app.services.idempotency_service import check_idempotency, store_result
from app.services.dependency_service import fetch_external_data
from app.audit.audit_logger import log_rule_result, log_decision
from app.utils.validators import validate_request_data
from app.models.workflow_state import WorkflowState

# Path to workflow configuration
WORKFLOW_CONFIG_PATH = os.path.join(
    os.path.dirname(__file__), "..", "config", "workflow_config.json"
)


def load_workflow_config(workflow_type: str) -> Optional[Dict]:
    """Load workflow step configuration for the given type."""
    with open(WORKFLOW_CONFIG_PATH, "r") as f:
        config = json.load(f)
    return config.get(workflow_type)


def run_workflow(
    request_id: str,
    workflow_type: str,
    data: Dict[str, Any],
    db: Session,
    rules_config_path: str = None,
) -> Dict[str, Any]:
    """
    Execute the full workflow pipeline for a request.

    Args:
        request_id: Unique request identifier.
        workflow_type: Which workflow to run (e.g. 'loan_approval').
        data: The business data payload.
        db: Database session.
        rules_config_path: Optional override for rules config (used in testing).

    Returns:
        Dict with keys: request_id, status, rules_triggered, message.

    Raises:
        ValueError: If workflow_type is unknown or validation fails.
    """

    # ── Step 0: Idempotency check ──────────────────────────────────
    cached = check_idempotency(request_id, db)
    if cached:
        return cached

    # ── Step 1: RECEIVED ───────────────────────────────────────────
    update_state(request_id, workflow_type, WorkflowState.RECEIVED, db)

    # ── Step 2: Load workflow config & VALIDATE ────────────────────
    workflow_config = load_workflow_config(workflow_type)
    if not workflow_config:
        update_state(request_id, workflow_type, WorkflowState.FAILED, db)
        return {
            "request_id": request_id,
            "status": WorkflowState.FAILED.value,
            "rules_triggered": None,
            "message": f"Unknown workflow type: {workflow_type}",
        }

    update_state(request_id, workflow_type, WorkflowState.VALIDATING, db)
    required = workflow_config.get("required_fields", [])
    is_valid, validation_msg = validate_request_data(data, required)
    if not is_valid:
        update_state(request_id, workflow_type, WorkflowState.FAILED, db)
        result = {
            "request_id": request_id,
            "status": WorkflowState.FAILED.value,
            "rules_triggered": None,
            "message": validation_msg,
        }
        store_result(request_id, result, db)
        return result

    # ── Step 3: Fetch external data (optional enrichment) ──────────
    try:
        external = fetch_external_data(data)
        data.update(external)
    except Exception:
        # External service failure is non-fatal if data already present
        pass

    # ── Step 4: RULE EVALUATION ────────────────────────────────────
    update_state(request_id, workflow_type, WorkflowState.RULE_EVALUATION, db)
    rule_results = evaluate_rules(data, rules_config_path)

    # Audit each rule
    for rule_name, rule_result in rule_results.items():
        log_rule_result(request_id, rule_name, rule_result, db)

    # ── Step 5: DECISION ───────────────────────────────────────────
    decision = make_decision(rule_results)
    update_state(request_id, workflow_type, WorkflowState(decision), db)

    # Audit the final decision
    log_decision(request_id, decision, db)

    result = {
        "request_id": request_id,
        "status": decision,
        "rules_triggered": rule_results,
        "message": f"Workflow '{workflow_type}' completed with decision: {decision}",
    }

    # ── Step 6: Store for idempotency ──────────────────────────────
    store_result(request_id, result, db)

    return result
