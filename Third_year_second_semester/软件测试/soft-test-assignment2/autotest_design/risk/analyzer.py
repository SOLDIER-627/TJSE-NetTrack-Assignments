"""
FR 2.0 — 风险评分与测试优先级（高 / 中 / 低）。

基于需求结构化字段与登录域关键词的启发式评分，用于课堂演示与可追溯排序。
"""

from __future__ import annotations

import re
from typing import Optional

from autotest_design.llm.config import LLMConfig
from autotest_design.models.requirements_model import StructuredRequirement
from autotest_design.models.risk_model import RiskRecord, TestPriority

_SECURITY_KW = re.compile(
    r"密码|口令|认证|授权|锁定|暴力|爆破|会话|token|session|csrf|xss|加密|hash",
    re.I,
)
_AVAILABILITY_KW = re.compile(r"超时|失效|无操作|空闲|可用性|性能|并发", re.I)


def _analyze_one(s: StructuredRequirement) -> RiskRecord:
    score = 3.0
    reasons: list[str] = []

    if _SECURITY_KW.search(s.text):
        score += 2.2
        reasons.append("涉及认证、凭据或会话安全")

    if "password" in s.inputs or "username" in s.inputs:
        score += 1.0
        reasons.append("覆盖身份标识或凭据输入域")

    if any("锁定" in ea or "账户锁定" in ea or "拒绝" in ea for ea in s.expected_actions):
        score += 1.2
        reasons.append("包含账户状态与安全响应")

    if _AVAILABILITY_KW.search(s.text):
        score += 0.8
        reasons.append("涉及时效或会话生命周期")

    score += min(2.0, 0.35 * max(0, len(s.conditions) - 1))
    score += min(1.5, 0.25 * len(s.data_ranges))

    score = round(min(10.0, max(1.0, score)), 2)

    if score >= 7.2:
        prio: TestPriority = "high"
    elif score >= 5.0:
        prio = "medium"
    else:
        prio = "low"

    core = "；".join(reasons) if reasons else "通用功能需求，默认中等暴露面"
    rationale = f"{core}。综合风险分 {score}/10 → 测试优先级 {prio}。"

    return RiskRecord(
        requirement_id=s.id,
        risk_score=score,
        test_priority=prio,
        rationale=rationale,
    )


def _analyze_risks_heuristic(structured: list[StructuredRequirement]) -> list[RiskRecord]:
    """启发式评分（原实现），作为 LLM 回退。"""
    return [_analyze_one(s) for s in structured]


def analyze_risks(
    structured: list[StructuredRequirement],
    llm_config: Optional[LLMConfig] = None,
) -> list[RiskRecord]:
    """FR 2.0: 风险分析。LLM 优先，异常时回退到启发式。"""
    if llm_config is not None:
        try:
            from autotest_design.risk.llm_analyzer import analyze_risks_llm
            return analyze_risks_llm(structured, llm_config)
        except Exception:
            pass  # fallback to heuristic
    return _analyze_risks_heuristic(structured)


def analyze_risks_stub(structured: list[StructuredRequirement]) -> list[RiskRecord]:
    return analyze_risks(structured)
