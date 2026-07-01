"""FR 6.0 — LLM-based review suggestions."""

from __future__ import annotations

import json
from typing import Optional

from ..llm.client import LLMClient
from ..llm.config import LLMConfig
from ..models.requirements_model import StructuredRequirement
from ..models.risk_model import RiskRecord
from ..models.testcase_model import BlackBoxCase

SYSTEM_PROMPT = """\
你是一位专业的软件测试审查员。你的任务是分析测试套件的完整性和质量，并提供改进建议。

你需要从以下角度分析：

1. **覆盖率分析**：
   - 是否有需求未被测试用例覆盖？
   - 高风险需求是否有足够的测试用例？
   - 边界值和异常场景是否充分覆盖？

2. **测试技术使用**：
   - 等价类划分是否合理？
   - 边界值分析是否完整？
   - 决策表是否覆盖所有条件组合？

3. **测试数据质量**：
   - 测试数据是否具体可执行？
   - 是否覆盖了有效和无效等价类？
   - 边界值是否准确？

4. **预期结果**：
   - 预期结果是否明确可验证？
   - 是否与需求约束一致？

对于每条建议，提供：
- **type**: 建议类型（coverage_gap / technique_issue / data_issue / expected_issue / other）
- **target_id**: 目标 ID（需求 ID 或用例 ID）
- **description**: 建议描述（中文）
- **severity**: 严重程度（high / medium / low）

最后给出整体评估（overall_assessment）。"""

USER_PROMPT_TEMPLATE = """\
请分析以下测试套件，提供改进建议。

需求列表：
{requirements_json}

风险评估：
{risks_json}

测试用例：
{cases_json}

请以 JSON 格式输出：
{{
  "suggestions": [
    {{
      "type": "coverage_gap",
      "target_id": "REQ-L01",
      "description": "该需求缺少空值测试用例",
      "severity": "medium"
    }}
  ],
  "overall_assessment": "测试套件整体覆盖较好，但建议补充边界值测试..."
}}

注意：只输出 JSON，不要输出其他内容。"""


def get_review_suggestions(
    requirements: list[StructuredRequirement],
    risks: list[RiskRecord],
    cases: list[BlackBoxCase],
    llm_config: LLMConfig,
) -> dict:
    """Use LLM to analyze test suite and provide improvement suggestions."""
    client = LLMClient(llm_config)

    # Prepare requirements for prompt
    reqs_for_prompt = []
    for r in requirements:
        reqs_for_prompt.append({
            "id": r.id,
            "text": r.text,
            "inputs": r.inputs,
            "data_ranges": r.data_ranges,
            "conditions": r.conditions,
        })

    # Prepare risks for prompt
    risks_for_prompt = []
    for r in risks:
        risks_for_prompt.append({
            "requirement_id": r.requirement_id,
            "risk_score": r.risk_score,
            "test_priority": r.test_priority,
        })

    # Prepare cases for prompt
    cases_for_prompt = []
    for c in cases:
        cases_for_prompt.append({
            "id": c.id,
            "technique": c.technique,
            "title": c.title,
            "test_data": c.test_data,
            "expected": c.expected,
            "traces_to_requirement_ids": c.traces_to_requirement_ids,
        })

    user_prompt = USER_PROMPT_TEMPLATE.format(
        requirements_json=json.dumps(reqs_for_prompt, ensure_ascii=False, indent=2),
        risks_json=json.dumps(risks_for_prompt, ensure_ascii=False, indent=2),
        cases_json=json.dumps(cases_for_prompt, ensure_ascii=False, indent=2),
    )

    result = client.chat_json(SYSTEM_PROMPT, user_prompt, temperature=0.2)

    if isinstance(result, dict):
        # Ensure suggestions is a list
        suggestions = result.get("suggestions", [])
        if not isinstance(suggestions, list):
            suggestions = []
        # Ensure overall_assessment is a string
        overall = result.get("overall_assessment", "")
        if not isinstance(overall, str):
            overall = str(overall)
        return {
            "suggestions": suggestions,
            "overall_assessment": overall,
        }

    return {"suggestions": [], "overall_assessment": "无法生成评估"}
