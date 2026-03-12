"""
Decision Engine — makes the final decision based on rule evaluation results.

Decision logic:
    - All rules PASS  →  APPROVED
    - Any rule FAIL   →  REJECTED
    - Exception / unknown  →  MANUAL_REVIEW
"""

from typing import Dict

from app.models.workflow_state import WorkflowState


def make_decision(rule_results: Dict[str, str]) -> str:
    """
    Determine the final workflow decision from rule results.

    Args:
        rule_results: Dict of rule_name → "PASS" or "FAIL".

    Returns:
        One of: "APPROVED", "REJECTED", "MANUAL_REVIEW".

    Examples:
        >>> make_decision({"salary_check": "PASS", "credit_check": "PASS"})
        "APPROVED"
        >>> make_decision({"salary_check": "PASS", "credit_check": "FAIL"})
        "REJECTED"
    """
    try:
        if not rule_results:
            return WorkflowState.MANUAL_REVIEW.value

        values = list(rule_results.values())

        if all(v == "PASS" for v in values):
            return WorkflowState.APPROVED.value
        elif any(v == "FAIL" for v in values):
            return WorkflowState.REJECTED.value
        else:
            return WorkflowState.MANUAL_REVIEW.value

    except Exception:
        return WorkflowState.MANUAL_REVIEW.value
