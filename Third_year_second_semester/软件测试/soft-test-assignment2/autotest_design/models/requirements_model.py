from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any


@dataclass
class RawRequirement:
    """FR 1.0：导入后的原始需求行。"""

    id: str
    text: str
    source: str  # e.g. "csv:path", "text:path", "stdin"
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class StructuredRequirement:
    """FR 1.1：结构化后的需求（字段由组员补全）。"""

    id: str
    text: str
    inputs: list[str] = field(default_factory=list)
    data_ranges: list[str] = field(default_factory=list)
    conditions: list[str] = field(default_factory=list)
    expected_actions: list[str] = field(default_factory=list)
    notes: str = ""

    def to_dict(self) -> dict:
        return asdict(self)
