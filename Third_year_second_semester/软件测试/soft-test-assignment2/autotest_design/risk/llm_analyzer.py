"""FR 2.0 — LLM-based risk analysis."""

from __future__ import annotations

import json
from typing import Optional

from ..llm.client import LLMClient
from ..llm.config import LLMConfig
from ..models.requirements_model import StructuredRequirement
from ..models.risk_model import RiskRecord, TestPriority

SYSTEM_PROMPT = """\
你是一位专业的软件风险分析师。你的任务是评估每条需求的测试风险和优先级。

对于每条需求，你需要评估以下字段：

1. **risk_score**: 风险评分（1-10，整数），考虑以下因素：
   - 安全性：涉及认证、凭据、会话、加密等 → 高风险
   - 复杂性：条件分支多、输入域多、约束复杂 → 中高风险
   - 业务影响：涉及账户状态、权限变更、资金操作 → 高风险
   - 可用性：涉及超时、失效、并发 → 中风险
   - 一般功能需求 → 低风险
2. **test_priority**: 测试优先级（high/medium/low），基于风险评分：
   - 7-10 → high
   - 4-6 → medium
   - 1-3 → low
3. **rationale**: 风险理由（一段简短的中文说明，解释为什么给出该评分和优先级）

规则：
- 评分要合理，不要所有需求都给相同分数
- 安全相关需求应优先测试
- rationale 要具体，说明风险来源
- 优先级必须与评分一致"""

USER_PROMPT_TEMPLATE = """\
请分析以下结构化需求，评估每条需求的测试风险和优先级。

结构化需求列表：
{structured_json}

请以 JSON 数组格式输出，每个元素对应一条需求，格式如下：
[
  {{
    "requirement_id": "REQ-L01",
    "risk_score": 8,
    "test_priority": "high",
    "rationale": "涉及用户认证与凭据安全，密码长度和复杂度约束直接影响系统安全性，应优先测试。"
  }}
]

注意：只输出 JSON，不要输出其他内容。"""


def analyze_risks_llm(
    structured: list[StructuredRequirement],
    llm_config: LLMConfig,
) -> list[RiskRecord]:
    """Use LLM to analyze risks. Returns list of RiskRecord."""
    client = LLMClient(llm_config)

    # Prepare input: serialize structured requirements for LLM
    reqs_for_prompt = []
    for s in structured:
        reqs_for_prompt.append({
            "id": s.id,
            "text": s.text,
            "inputs": s.inputs,
            "data_ranges": s.data_ranges,
            "conditions": s.conditions,
            "expected_actions": s.expected_actions,
            "notes": s.notes,
        })

    user_prompt = USER_PROMPT_TEMPLATE.format(
        structured_json=json.dumps(reqs_for_prompt, ensure_ascii=False, indent=2)
    )

    result = client.chat_json(SYSTEM_PROMPT, user_prompt, temperature=0.1)

    if isinstance(result, dict):
        result = [result]

    records: list[RiskRecord] = []
    for item in result:
        rid = item.get("requirement_id", item.get("id", ""))
        score = item.get("risk_score", 5)
        # Ensure score is numeric and in valid range
        try:
            score = float(score)
        except (TypeError, ValueError):
            score = 5.0
        score = round(min(10.0, max(1.0, score)), 2)

        prio_str = item.get("test_priority", "medium").lower()
        if prio_str not in ("high", "medium", "low"):
            # Derive priority from score if LLM gave invalid value
            if score >= 7.0:
                prio_str = "high"
            elif score >= 4.0:
                prio_str = "medium"
            else:
                prio_str = "low"
        prio: TestPriority = prio_str

        rationale = item.get("rationale", "")

        records.append(RiskRecord(
            requirement_id=rid,
            risk_score=score,
            test_priority=prio,
            rationale=rationale,
        ))

    return records