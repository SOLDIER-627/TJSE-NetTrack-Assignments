# FR 6.0 — 交互式审查建议 提示词

## 功能

分析测试套件的完整性和质量，提供改进建议。

## System Prompt

```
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

最后给出整体评估（overall_assessment）。
```

## User Prompt 模板

```
请分析以下测试套件，提供改进建议。

需求列表：
{{REQUIREMENTS_JSON}}

风险评估：
{{RISKS_JSON}}

测试用例：
{{CASES_JSON}}

请以 JSON 格式输出：
```json
{
  "suggestions": [
    {
      "type": "coverage_gap",
      "target_id": "REQ-L01",
      "description": "该需求缺少空值测试用例",
      "severity": "medium"
    }
  ],
  "overall_assessment": "测试套件整体覆盖较好，但建议补充边界值测试..."
}
```

注意：只输出 JSON，不要输出其他内容。
```

## 变量定义

| 变量 | 类型 | 说明 |
|------|------|------|
| `{{REQUIREMENTS_JSON}}` | JSON 数组 | 需求列表，每条含 `id`, `text`, `inputs`, `data_ranges`, `conditions` |
| `{{RISKS_JSON}}` | JSON 数组 | 风险评估列表，每条含 `requirement_id`, `risk_score`, `test_priority` |
| `{{CASES_JSON}}` | JSON 数组 | 测试用例列表，每条含 `id`, `technique`, `title`, `test_data`, `expected`, `traces_to_requirement_ids` |

## 输出 JSON Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["suggestions", "overall_assessment"],
  "properties": {
    "suggestions": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["type", "target_id", "description", "severity"],
        "properties": {
          "type": {"type": "string", "enum": ["coverage_gap", "technique_issue", "data_issue", "expected_issue", "other"]},
          "target_id": {"type": "string"},
          "description": {"type": "string"},
          "severity": {"type": "string", "enum": ["high", "medium", "low"]}
        }
      }
    },
    "overall_assessment": {"type": "string"}
  }
}
```

## 示例

### 输入

需求：
```json
[
  {"id": "REQ-L01", "text": "用户名长度3-32，仅允许字母数字与下划线", "inputs": ["username"], "data_ranges": ["长度约束 3–32（字符）"], "conditions": ["仅允许字母数字与下划线"]},
  {"id": "REQ-L03", "text": "连续5次登录失败后锁定账户30分钟", "inputs": ["username", "session"], "data_ranges": ["次数阈值 5 次", "时间窗口 30 分钟"], "conditions": []}
]
```

风险：
```json
[
  {"requirement_id": "REQ-L01", "risk_score": 4, "test_priority": "medium"},
  {"requirement_id": "REQ-L03", "risk_score": 8, "test_priority": "high"}
]
```

用例：
```json
[
  {"id": "REQ-L01-EP-01", "technique": "equivalence_partitioning", "title": "有效等价类-合法用户名", "test_data": {"username": "testuser"}, "expected": "认证流程继续", "traces_to_requirement_ids": ["REQ-L01"]}
]
```

### 输出

```json
{
  "suggestions": [
    {
      "type": "coverage_gap",
      "target_id": "REQ-L01",
      "description": "缺少边界值测试用例，建议补充长度为2、3、32、33的边界值测试",
      "severity": "high"
    },
    {
      "type": "coverage_gap",
      "target_id": "REQ-L01",
      "description": "缺少非法字符测试用例，建议补充包含空格、中文、特殊字符的测试",
      "severity": "medium"
    },
    {
      "type": "coverage_gap",
      "target_id": "REQ-L03",
      "description": "高风险需求缺少测试用例，建议优先补充等价类和边界值测试",
      "severity": "high"
    },
    {
      "type": "technique_issue",
      "target_id": "REQ-L01-EP-01",
      "description": "测试数据过于简单，建议使用更具代表性的用户名（如包含数字和下划线）",
      "severity": "low"
    }
  ],
  "overall_assessment": "测试套件覆盖率不足，高风险需求 REQ-L03 完全缺失测试用例。建议优先补充 REQ-L03 的测试用例，并为 REQ-L01 增加边界值和非法字符测试。"
}
```

## 实现

- 提示词代码：`autotest_design/review/llm_suggest.py`
- 集成入口：`get_review_suggestions(requirements, risks, cases, llm_config)`
- 审查会话：`autotest_design/review/session.py` → `ReviewSession` 类
