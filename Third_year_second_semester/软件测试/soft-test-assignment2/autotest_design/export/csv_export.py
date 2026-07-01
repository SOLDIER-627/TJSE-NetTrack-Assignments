"""
FR 6.0 — CSV 导出（简化：每行一条用例）。
"""

from __future__ import annotations

import csv
from pathlib import Path

from autotest_design.models.testcase_model import TestSuiteArtifact


def write_suite_csv(artifact: TestSuiteArtifact, path: Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "id",
        "technique",
        "title",
        "expected",
        "traces_to_requirement_ids",
    ]
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for c in artifact.cases:
            w.writerow(
                {
                    "id": c.id,
                    "technique": c.technique,
                    "title": c.title,
                    "expected": c.expected,
                    "traces_to_requirement_ids": ";".join(c.traces_to_requirement_ids),
                }
            )
