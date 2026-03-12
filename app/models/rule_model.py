"""
Pydantic models for business rules.
"""

from pydantic import BaseModel
from typing import List


class RuleModel(BaseModel):
    """
    A single business rule loaded from configuration.

    Attributes:
        name: Human-readable rule identifier (e.g. 'salary_check').
        condition: Expression string to evaluate (e.g. 'salary > 30000').
    """
    name: str
    condition: str


class RulesConfig(BaseModel):
    """
    Container for a list of rules loaded from rules_config.json.
    """
    rules: List[RuleModel]
