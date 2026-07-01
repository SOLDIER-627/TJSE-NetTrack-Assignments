"""
FR 6.0 — JSON 导出。
"""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from autotest_design.models.testcase_model import TestSuiteArtifact


def write_suite_json(artifact: TestSuiteArtifact, path: Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "name": artifact.name,
        "meta": artifact.meta,
        "structured_requirements": [asdict(s) for s in artifact.structured_requirements],
        "whitebox": artifact.whitebox,
        "cases": [asdict(c) for c in artifact.cases],
        "risks": [asdict(r) for r in artifact.risks],
    }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
