"""FR 1.1 — LLM-based requirement structuring."""

from __future__ import annotations

import json
from typing import Optional

from ..llm.client import LLMClient
from ..llm.config import LLMConfig
from ..models.requirements_model import StructuredReq, InputField, DataRange

SYSTEM_PROMPT = """\
你是一位专业的软件需求工程师。你的任务是从需求文本中提取结构化信息。

对于每条需求，你需要提取以下字段：

1. **input_fields**: 输入字段列表，每个字段包含 name（字段名）和 type（数据类型：string/integer/float/boolean/datetime）
2. **data_ranges**: 数据范围约束，每个包含 field（字段名）、min（最小值，可为空）、max（最大值，可为空）、min_inclusive（是否包含最小值，默认true）、max_inclusive（是否包含最大值，默认true）
3. **conditions**: 业务条件/约束列表（字符串数组）
4. **expected_actions**: 预期行为/动作列表（字符串数组）
5. **notes**: 补充说明（字符串，可为空）

规则：
- 仔细阅读需求文本，不要遗漏任何约束条件
- 数据类型要合理推断（"长度"→string，"次数"→integer，"金额"→float等）
- 边界值要精确提取（如"3-32个字符"→min=3, max=32）
- 条件和预期动作要完整提取，不要合并或省略
- 如果某字段无法从需求中提取，使用空数组或空字符串
"""

USER_PROMPT_TEMPLATE = """\
请分析以下需求，提取结构化信息。

需求列表：
{requirements_json}

请以 JSON 数组格式输出，每个元素对应一条需求，格式如下：
[
  {{
    "id": "REQ-L01",
    "input_fields": [{{"name": "用户名", "type": "string"}}],
    "data_ranges": [{{"field": "用户名", "min": 3, "max": 32, "min_inclusive": true, "max_inclusive": true}}],
    "conditions": ["仅允许字母数字与下划线"],
    "expected_actions": [],
    "notes": ""
  }}
]

注意：只输出 JSON，不要输出其他内容。"""


def structure_requirements_llm(
    raw_reqs: list[dict],
    llm_config: LLMConfig,
) -> list[StructuredReq]:
    """Use LLM to structure requirements. Returns list of StructuredReq."""
    client = LLMClient(llm_config)

    # Prepare input
    reqs_for_prompt = [{"id": r.get("id", ""), "text": r.get("text", "")} for r in raw_reqs]
    user_prompt = USER_PROMPT_TEMPLATE.format(
        requirements_json=json.dumps(reqs_for_prompt, ensure_ascii=False, indent=2)
    )

    result = client.chat_json(SYSTEM_PROMPT, user_prompt, temperature=0.1)

    if isinstance(result, dict):
        result = [result]

    structured = []
    for item in result:
        rid = item.get("id", "")
        input_fields = [
            InputField(name=f.get("name", ""), type=f.get("type", "string"))
            for f in item.get("input_fields", [])
        ]
        data_ranges = []
        for dr in item.get("data_ranges", []):
            data_ranges.append(DataRange(
                field=dr.get("field", ""),
                min=dr.get("min"),
                max=dr.get("max"),
                min_inclusive=dr.get("min_inclusive", True),
                max_inclusive=dr.get("max_inclusive", True),
            ))
        conditions = item.get("conditions", [])
        expected_actions = item.get("expected_actions", [])
        notes = item.get("notes", "")

        # Find original text from raw_reqs
        original_text = ""
        for r in raw_reqs:
            if r.get("id") == rid:
                original_text = r.get("text", "")
                break

        structured.append(StructuredReq(
            id=rid,
            original_text=original_text,
            input_fields=input_fields,
            data_ranges=data_ranges,
            conditions=conditions,
            expected_actions=expected_actions,
            notes=notes,
        ))

    return structured
