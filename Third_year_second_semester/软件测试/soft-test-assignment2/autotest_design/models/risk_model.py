from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Literal

TestPriority = Literal["high", "medium", "low"]


@dataclass
class RiskRecord:
    """FR 2.0：单条需求的风险与优先级（算法由 risk/ 实现）。"""

    requirement_id: str
    risk_score: float
    test_priority: TestPriority
    rationale: str = ""

    def to_dict(self) -> dict:
        return asdict(self)
