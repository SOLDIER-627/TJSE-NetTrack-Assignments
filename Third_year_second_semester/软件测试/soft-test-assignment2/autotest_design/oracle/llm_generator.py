"""FR 5.0 — LLM-based test oracle synthesis."""

from __future__ import annotations

import json
from typing import Optional

from ..llm.client import LLMClient
from ..llm.config import LLMConfig
from ..models.requirements_model import StructuredRequirement
from ..models.testcase_model import BlackBoxCase

SYSTEM_PROMPT = """\
你是一位专业的软件测试预言专家。你的任务是为每个测试用例合成精确的预期结果。

预期结果应该：
1. 具体且可验证——不要写"系统正常处理"，要写"系统返回200状态码，用户成功登录并跳转至首页"
2. 与测试数据一致——根据 test_data 中的具体值推断结果
3. 与需求约束一致——参考关联需求的条件约束和预期动作
4. 区分成功和失败场景——明确说明系统应该接受还是拒绝

规则：
- 预期结果用中文描述
- 要包含可观察的行为（页面跳转、错误提示、状态变更等）
- 不要使用模糊表述（如"系统正常响应"、"处理成功"）
- 对于边界值用例，要明确说明是否在校验范围内

禁止使用的表述（出现即视为不合格）：
- "验证系统在边界附近的行为"
- "按条件组合逐一核对系统响应"
- "系统根据…处理/响应"
- 标题标明「无效」时，expected 不得写「校验通过」或「进入认证流程」"""

USER_PROMPT_TEMPLATE = """\
请为以下测试用例合成精确的预期结果。

关联的结构化需求：
{structured_json}

测试用例：
{case_json}

请以 JSON 格式输出：
{{
  "case_id": "REQ-L01-EP-01",
  "expected": "系统返回200状态码，认证成功，页面跳转至用户首页"
}}

注意：只输出 JSON，不要输出其他内容。"""


def synthesize_oracle_llm(
    case: BlackBoxCase,
    structured: list[StructuredRequirement],
    llm_config: LLMConfig,
) -> str:
    """Use LLM to synthesize test oracle for a single case."""
    client = LLMClient(llm_config)

    # Find related requirements
    related_reqs = [
        s for s in structured
        if s.id in (case.traces_to_requirement_ids or [])
    ]
    reqs_for_prompt = []
    for s in related_reqs:
        reqs_for_prompt.append({
            "id": s.id,
            "text": s.text,
            "inputs": s.inputs,
            "data_ranges": s.data_ranges,
            "conditions": s.conditions,
            "expected_actions": s.expected_actions,
        })

    case_for_prompt = {
        "id": case.id,
        "technique": case.technique,
        "title": case.title,
        "steps": case.steps,
        "test_data": case.test_data,
        "current_expected": case.expected,
    }

    user_prompt = USER_PROMPT_TEMPLATE.format(
        structured_json=json.dumps(reqs_for_prompt, ensure_ascii=False, indent=2),
        case_json=json.dumps(case_for_prompt, ensure_ascii=False, indent=2),
    )

    result = client.chat_json(SYSTEM_PROMPT, user_prompt, temperature=0.1)

    if isinstance(result, dict):
        return result.get("expected", "")
    return ""
