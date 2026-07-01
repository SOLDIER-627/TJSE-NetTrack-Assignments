from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any, Literal

Technique = Literal["equivalence_partitioning", "boundary_value_analysis", "decision_table", "other"]


@dataclass
class BlackBoxCase:
    """FR 3.0：黑盒测试用例占位。"""

    id: str
    technique: Technique
    title: str
    steps: list[str] = field(default_factory=list)
    test_data: dict[str, Any] = field(default_factory=dict)
    expected: str = ""
    traces_to_requirement_ids: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class TestSuiteArtifact:
    """FR 6.0 / 7.0：可导出的套件视图。"""

    name: str
    cases: list[BlackBoxCase] = field(default_factory=list)
    risks: list[Any] = field(default_factory=list)
    structured_requirements: list[Any] = field(default_factory=list)
    whitebox: dict[str, Any] | None = None
    meta: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "cases": [c.to_dict() for c in self.cases],
            "risks": [r.to_dict() if hasattr(r, "to_dict") else r for r in self.risks],
            "structured_requirements": [s.to_dict() if hasattr(s, "to_dict") else s for s in self.structured_requirements],
            "whitebox": self.whitebox,
            "meta": self.meta,
        }
