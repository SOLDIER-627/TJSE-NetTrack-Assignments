"""
FR 7.0 — 套件优化：按关联需求的测试优先级与风险分对用例排序（风险驱动编排）。
"""

from __future__ import annotations

from autotest_design.models.risk_model import RiskRecord
from autotest_design.models.testcase_model import BlackBoxCase


def optimize_suite_by_risk(cases: list[BlackBoxCase], risks: list[RiskRecord]) -> list[BlackBoxCase]:
    prio_rank = {"high": 0, "medium": 1, "low": 2}
    best_for_req: dict[str, tuple[int, float]] = {}
    for r in risks:
        best_for_req[r.requirement_id] = (prio_rank[r.test_priority], -float(r.risk_score))

    def sort_key(c: BlackBoxCase) -> tuple[int, float, str]:
        tier = 99
        score = 0.0
        for rid in c.traces_to_requirement_ids:
            pr = best_for_req.get(rid)
            if pr is None:
                continue
            if pr[0] < tier:
                tier = pr[0]
                score = pr[1]
            elif pr[0] == tier:
                score = min(score, pr[1])
        return (tier, score, c.id)

    return sorted(cases, key=sort_key)


def optimize_suite_stub(cases: list[BlackBoxCase], risks: list[RiskRecord] | None = None) -> list[BlackBoxCase]:
    if risks is None:
        return list(cases)
    return optimize_suite_by_risk(cases, risks)
