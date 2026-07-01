"""FR 3.0 — LLM-based black-box test case generation."""

from __future__ import annotations

import json
from typing import Optional

from ..llm.client import LLMClient
from ..llm.config import LLMConfig
from ..models.requirements_model import StructuredRequirement
from ..models.risk_model import RiskRecord
from ..models.testcase_model import BlackBoxCase

SYSTEM_PROMPT = """\
你是一位专业的软件测试设计师，精通 ISO 29119-4 测试设计技术。

## 核心原则（必须严格遵守）

1. **理解需求约束**：每个需求定义特定字段的约束，生成用例前先确认约束对象
2. **测试数据必须精确**：边界值用例的 test_data 必须与标题声明的值一致
3. **预期结果必须正确**：有效输入→通过，无效输入→失败（这是最重要的规则！）
4. **预期结果必须具体**：禁止使用模糊表述，必须包含可验证的具体行为

## 测试技术

### 边界值分析（boundary_value_analysis）
- 测试边界：最小值-1、最小值、最小值+1、最大值-1、最大值、最大值+1
- **有效边界判定规则**：
  - 最小值、最小值+1、最大值-1、最大值 → 有效边界 → 预期结果必须包含"通过"、"成功"、"继续"等正向词汇
  - 最小值-1、最大值+1 → 无效边界 → 预期结果必须包含"失败"、"拒绝"、"提示"等负向词汇
- **预期结果模板**：
  - 有效边界："长度校验通过，继续认证流程" 或 "格式校验通过，系统接受输入"
  - 无效边界（低于下界）："长度校验失败，提示至少X个字符" 或 "输入被拒绝，提示长度不足"
  - 无效边界（超过上界）："长度校验失败，提示不超过X个字符" 或 "输入被拒绝，提示长度超限"

### 等价类划分（equivalence_partitioning）
- 有效等价类：满足所有约束的输入 → 预期结果必须描述成功场景
- 无效等价类：空值、超范围、格式错误、权限不足 → 预期结果必须描述失败场景和具体错误提示

### 决策表测试（decision_table）
- 必须覆盖所有条件组合（包括正常和异常场景）
- 每种组合都要有明确的预期结果
- 必须包含：正常成功场景、权限不足场景、前置条件不满足场景

## 输出格式

输出 JSON 数组，每个元素包含以下字段：
- id: 用例编号，格式如 "REQ-XXX-BV-01"
- technique: 使用的技术（equivalence_partitioning / boundary_value_analysis / decision_table）
- title: 用例标题（简短中文描述，包含具体测试值和有效/无效标注）
- steps: 测试步骤列表（字符串数组，具体可执行）
- test_data: 测试数据（键值对字典，值必须是具体值，禁止占位符）
- expected: 预期结果（具体可验证的描述，禁止模糊表述）
- traces_to_requirement_ids: 关联的需求ID列表

## 预期结果规范（必须遵守）

### 禁止的模糊表述
- ❌ "系统正常处理"
- ❌ "预期系统按业务规则处理"
- ❌ "验证系统在边界附近的行为"
- ❌ "可能通过或拒绝"

### 正确的预期结果格式
- ✅ "长度校验通过，认证流程继续"
- ✅ "长度校验失败，提示用户名至少3个字符"
- ✅ "账户被锁定，提示'账户已锁定，请15分钟后重试'"
- ✅ "登录失败，提示'用户名或密码错误'，账户未被锁定"

## 常见错误（禁止）

1. 边界值用例的 test_data 与标题声明的值不一致
2. 有效边界值预期"失败"，或无效边界值预期"通过"（严重错误！）
3. 测试字段与需求定义的约束字段不匹配
4. 决策表缺少异常场景（如权限校验失败）
5. 使用占位符（如 "min"、"max"）代替具体值
6. 预期结果使用模糊表述（如"系统正常响应"）"""

USER_PROMPT_TEMPLATE = """\
请根据以下结构化需求和风险评估，生成黑盒测试用例。

结构化需求列表：
{structured_json}

风险评估列表：
{risk_json}

## 生成要求

### 1. 边界值用例（boundary_value_analysis）
- 必须为每个有数值范围的字段生成边界值用例
- test_data 必须使用与标题一致的具体值
- **预期结果必须正确**：
  - 有效边界（min, min+1, max-1, max）→ 预期必须包含"通过"或"成功"
  - 无效边界（min-1, max+1）→ 预期必须包含"失败"或"拒绝"

### 2. 等价类用例（equivalence_partitioning）
- 有效等价类：预期结果描述成功场景
- 无效等价类：预期结果描述失败场景和具体错误提示

### 3. 决策表用例（decision_table）
- 必须覆盖所有条件组合
- 必须包含异常场景（权限不足、前置条件不满足等）
- 每种组合都要有明确的预期结果

### 4. 预期结果规范
- 必须具体可验证，禁止模糊表述
- 必须包含可观察的系统行为（错误提示、页面跳转、状态变更等）

## 边界值预期结果对照表

| 边界类型 | 示例值 | 有效性 | 预期结果示例 |
|---------|--------|--------|-------------|
| 最小值-1 | 长度=2（下界3） | 无效 | "长度校验失败，提示至少3个字符" |
| 最小值 | 长度=3（下界） | 有效 | "长度校验通过，继续认证流程" |
| 最大值 | 长度=32（上界） | 有效 | "长度校验通过，继续认证流程" |
| 最大值+1 | 长度=33（上界32） | 无效 | "长度校验失败，提示不超过32个字符" |

## 示例

需求：REQ-002 密码长度 8-128 字符

正确用例输出格式：
[
  {{
    "id": "REQ-002-BV-01",
    "technique": "boundary_value_analysis",
    "title": "边界值-密码长度=8（下界，有效）",
    "steps": ["输入用户名 testuser", "输入8字符密码 Pass123!", "提交"],
    "test_data": {{ "username": "testuser", "password": "Pass123!" }},
    "expected": "密码长度校验通过，继续认证流程",
    "traces_to_requirement_ids": ["REQ-002"]
  }},
  {{
    "id": "REQ-002-BV-02",
    "technique": "boundary_value_analysis",
    "title": "边界值-密码长度=7（低于下界，无效）",
    "steps": ["输入用户名 testuser", "输入7字符密码 Pass12!", "提交"],
    "test_data": {{ "username": "testuser", "password": "Pass12!" }},
    "expected": "密码长度校验失败，提示密码长度至少8个字符",
    "traces_to_requirement_ids": ["REQ-002"]
  }},
  {{
    "id": "REQ-002-BV-03",
    "technique": "boundary_value_analysis",
    "title": "边界值-密码长度=128（上界，有效）",
    "steps": ["输入用户名 testuser", "输入128字符密码", "提交"],
    "test_data": {{ "username": "testuser", "password": "VeryLongPassword123!...(共128字符)" }},
    "expected": "密码长度校验通过，继续认证流程",
    "traces_to_requirement_ids": ["REQ-002"]
  }},
  {{
    "id": "REQ-002-BV-04",
    "technique": "boundary_value_analysis",
    "title": "边界值-密码长度=129（超过上界，无效）",
    "steps": ["输入用户名 testuser", "输入129字符密码", "提交"],
    "test_data": {{ "username": "testuser", "password": "VeryLongPassword123!...(共129字符)" }},
    "expected": "密码长度校验失败，提示密码长度不超过128个字符",
    "traces_to_requirement_ids": ["REQ-002"]
  }}
]

## 错误示例（禁止）

❌ 错误1：预期结果与有效性不匹配
- 标题"密码长度=7（无效）"但预期"校验通过"
- 正确应为：预期"校验失败，提示至少8个字符"

❌ 错误2：预期结果模糊
- 预期"系统按业务规则处理"
- 正确应为：预期"账户被锁定，提示'账户已锁定，请稍后重试'"

❌ 错误3：test_data 与标题不一致
- 标题"密码长度=8"但 test_data 中密码是"Pass12!"（7字符）

只输出 JSON 数组，不要输出其他内容。"""


def generate_blackbox_llm(
    structured: list[StructuredRequirement],
    risks: list[RiskRecord],
    llm_config: LLMConfig,
) -> list[BlackBoxCase]:
    """Use LLM to generate black-box test cases. Returns list of BlackBoxCase."""
    client = LLMClient(llm_config)

    # Prepare structured requirements for prompt
    reqs_for_prompt = []
    # Build a mapping of requirement ID to data ranges for post-processing
    req_data_ranges: dict[str, list[str]] = {}
    # Build a mapping of input field to requirement ID for smart correction
    field_to_req: dict[str, str] = {}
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
        if s.data_ranges:
            req_data_ranges[s.id] = s.data_ranges
        # Map input fields to requirement ID based on text content
        for inp in s.inputs:
            if inp not in field_to_req:
                field_to_req[inp] = s.id

    # Prepare risk assessments for prompt
    risks_for_prompt = []
    for r in risks:
        risks_for_prompt.append({
            "requirement_id": r.requirement_id,
            "risk_score": r.risk_score,
            "test_priority": r.test_priority,
            "rationale": r.rationale,
        })

    user_prompt = USER_PROMPT_TEMPLATE.format(
        structured_json=json.dumps(reqs_for_prompt, ensure_ascii=False, indent=2),
        risk_json=json.dumps(risks_for_prompt, ensure_ascii=False, indent=2),
    )

    # 黑盒用例生成需要大量输出，设置较大的 max_tokens
    # 10 条需求每条约 10 个用例，每个用例约 200 tokens，需要约 20000 tokens
    result = client.chat_json(SYSTEM_PROMPT, user_prompt, temperature=0.2, max_tokens=32768)

    if isinstance(result, dict):
        result = [result]

    cases: list[BlackBoxCase] = []
    for item in result:
        case_id = item.get("id", "")
        technique = item.get("technique", "equivalence_partitioning")
        title = item.get("title", "")
        steps = item.get("steps", [])
        if not isinstance(steps, list):
            steps = [str(steps)]
        test_data = item.get("test_data", {})
        if isinstance(test_data, list):
            # LLM may return [{"field": "username", "value": "abc"}] format
            normalized = {}
            for d in test_data:
                if isinstance(d, dict) and "field" in d and "value" in d:
                    normalized[d["field"]] = d["value"]
                elif isinstance(d, dict):
                    for k, v in d.items():
                        normalized[k] = v
            test_data = normalized
        if not isinstance(test_data, dict):
            test_data = {}
        expected = item.get("expected", "")
        trace_ids = item.get("traces_to_requirement_ids", [])
        if isinstance(trace_ids, str):
            trace_ids = [trace_ids]

        # Post-process: fix boundary value expected results
        if technique == "boundary_value_analysis":
            expected = _fix_boundary_expected(expected, test_data, trace_ids, req_data_ranges, field_to_req, title)

        cases.append(BlackBoxCase(
            id=case_id,
            technique=technique,
            title=title,
            steps=steps,
            test_data=test_data,
            expected=expected,
            traces_to_requirement_ids=trace_ids,
        ))

    return cases


def _fix_boundary_expected(
    expected: str,
    test_data: dict,
    trace_ids: list[str],
    req_data_ranges: dict[str, list[str]],
    field_to_req: dict[str, str] = None,
    title: str = "",
) -> str:
    """Fix boundary value expected results based on test data.

    LLM sometimes generates incorrect expected results for boundary values.
    This function corrects them based on the actual test data values and title.
    """
    import re

    if field_to_req is None:
        field_to_req = {}

    # Smart range lookup: find the correct requirement based on test data field
    # This handles cases where LLM associates a test case to wrong requirement
    def get_ranges_for_field(field_name: str) -> list:
        """Get data ranges for a specific field by looking up the correct requirement."""
        # First, try to find the requirement that defines this field's constraints
        req_id = field_to_req.get(field_name)
        if req_id and req_id in req_data_ranges:
            return req_data_ranges[req_id]
        # Fallback: use trace_ids
        ranges = []
        for tid in trace_ids:
            if tid in req_data_ranges:
                ranges.extend(req_data_ranges[tid])
        return ranges

    # Extract numeric ranges from data_ranges
    def extract_ranges(range_list: list) -> list:
        result = []
        for dr in range_list:
            match = re.search(r'(\d+)\s*[–\-~]\s*(\d+)', dr)
            if match:
                result.append((int(match.group(1)), int(match.group(2))))
        return result

    # Determine if this is an invalid boundary from title
    title_lower = title.lower()
    is_invalid_by_title = any(kw in title_lower for kw in ["无效", "低于", "超过", "超界", "非法"])
    is_valid_by_title = any(kw in title_lower for kw in ["有效", "下界", "上界"]) and not is_invalid_by_title

    # Check test_data for boundary values - look for various field name patterns
    for key, value in test_data.items():
        # Determine which field this key relates to
        base_field = None
        if key.endswith("_length"):
            base_field = key.replace("_length", "")
        elif key.endswith("_sample"):
            base_field = key.replace("_sample", "")
        elif key in ("username", "password", "email"):
            base_field = key

        # Get the correct ranges for this field
        if base_field:
            ranges = extract_ranges(get_ranges_for_field(base_field))
        else:
            # Fallback: use all ranges from trace_ids
            ranges = []
            for req_id in trace_ids:
                ranges.extend(extract_ranges(req_data_ranges.get(req_id, [])))

        if not ranges:
            continue

        # Check for explicit length fields (username_length, password_length, etc.)
        if key.endswith("_length") and isinstance(value, int):
            for min_val, max_val in ranges:
                is_in_range = min_val <= value <= max_val
                # Always correct based on actual value, not just when expected is wrong
                if is_in_range:
                    # Valid boundary - should expect pass
                    if "失败" in expected or "不足" in expected or "超过" in expected or is_invalid_by_title:
                        return f"长度校验通过，认证流程继续"
                else:
                    # Invalid boundary - should expect fail
                    if value < min_val:
                        if "通过" in expected or "成功" in expected or is_valid_by_title:
                            return f"长度校验失败，提示至少{min_val}个字符"
                    elif value > max_val:
                        if "通过" in expected or "成功" in expected or is_valid_by_title:
                            return f"长度校验失败，提示不超过{max_val}个字符"

        # Check for sample fields (username_sample, password_sample, etc.)
        if key.endswith("_sample") and isinstance(value, str):
            length = len(value)
            for min_val, max_val in ranges:
                is_in_range = min_val <= length <= max_val
                if is_in_range:
                    if "失败" in expected or "不足" in expected or "超过" in expected or is_invalid_by_title:
                        return f"长度校验通过，认证流程继续"
                else:
                    if length < min_val:
                        if "通过" in expected or "成功" in expected or is_valid_by_title:
                            return f"长度校验失败，提示至少{min_val}个字符"
                    elif length > max_val:
                        if "通过" in expected or "成功" in expected or is_valid_by_title:
                            return f"长度校验失败，提示不超过{max_val}个字符"

        # Check for direct input fields (username, password, email)
        if key in ("username", "password", "email") and isinstance(value, str):
            length = len(value)
            for min_val, max_val in ranges:
                is_in_range = min_val <= length <= max_val
                if is_in_range:
                    # Valid boundary
                    if "失败" in expected or "不足" in expected or "超过" in expected or is_invalid_by_title:
                        return f"长度校验通过，认证流程继续"
                else:
                    # Invalid boundary
                    if length < min_val:
                        if "通过" in expected or "成功" in expected or is_valid_by_title:
                            return f"长度校验失败，提示至少{min_val}个字符"
                    elif length > max_val:
                        if "通过" in expected or "成功" in expected or is_valid_by_title:
                            return f"长度校验失败，提示不超过{max_val}个字符"

        # Check for idle_seconds, fail_count, etc. (numeric boundary values)
        if key in ("idle_seconds", "fail_count", "wrong_attempts") and isinstance(value, int):
            for min_val, max_val in ranges:
                if key == "idle_seconds":
                    if value <= max_val:
                        if "失效" in expected or "超时" in expected:
                            return f"会话仍有效，可正常访问受保护资源"
                    else:
                        if "有效" in expected and "失效" not in expected:
                            return f"会话已超时，需重新认证"
                elif key == "fail_count" or key == "wrong_attempts":
                    if value < max_val:
                        if "锁定" in expected:
                            return f"未达锁定阈值，可继续尝试登录"
                    else:
                        if "未达" in expected or "可继续" in expected:
                            return f"账户锁定生效，拒绝登录，需等待解锁"

    return expected
