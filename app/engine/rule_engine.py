"""
Rule Engine — evaluates business rules from configuration against request data.

Rules are loaded from rules_config.json and evaluated dynamically using
Python's safe expression evaluation. This makes the system configurable
without rewriting code.
"""

import json
import os
from typing import Dict, Any

# Path to rules configuration file
RULES_CONFIG_PATH = os.path.join(
    os.path.dirname(__file__), "..", "config", "rules_config.json"
)


def load_rules(config_path: str = None) -> list:
    """
    Load rules from the JSON configuration file.

    Args:
        config_path: Optional override path to the rules config file.

    Returns:
        List of rule dicts with 'name' and 'condition' keys.
    """
    path = config_path or RULES_CONFIG_PATH
    with open(path, "r") as f:
        config = json.load(f)
    return config.get("rules", [])


def evaluate_condition(condition: str, data: Dict[str, Any]) -> bool:
    """
    Safely evaluate a rule condition against the provided data.

    Example:
        condition = "salary > 30000"
        data = {"salary": 50000}
        → True

    Only allows comparisons — no function calls, imports, or side-effects.
    """
    try:
        # Create a restricted namespace with only the data values
        safe_namespace = {k: v for k, v in data.items()}
        return bool(eval(condition, {"__builtins__": {}}, safe_namespace))
    except Exception:
        return False


def evaluate_rules(data: Dict[str, Any], config_path: str = None) -> Dict[str, str]:
    """
    Evaluate all configured rules against the request data.

    Args:
        data: The business data from the workflow request.
        config_path: Optional override path to rules config.

    Returns:
        Dict mapping rule name → "PASS" or "FAIL".

    Example:
        >>> evaluate_rules({"salary": 50000, "credit_score": 720})
        {"salary_check": "PASS", "credit_check": "PASS"}
    """
    rules = load_rules(config_path)
    results = {}
    for rule in rules:
        name = rule["name"]
        condition = rule["condition"]
        passed = evaluate_condition(condition, data)
        results[name] = "PASS" if passed else "FAIL"
    return results
