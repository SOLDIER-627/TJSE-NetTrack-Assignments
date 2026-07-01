# FR 2.0 — 风险分析 提示词

## 功能

评估每条需求的测试风险评分、测试优先级和风险理由。

## System Prompt

```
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
- 优先级必须与评分一致
```

## User Prompt 模板

```
请分析以下结构化需求，评估每条需求的测试风险和优先级。

结构化需求列表：
{{STRUCTURED_JSON}}

请以 JSON 数组格式输出，每个元素对应一条需求，格式如下：
```json
[
  {
    "requirement_id": "REQ-L01",
    "risk_score": 8,
    "test_priority": "high",
    "rationale": "涉及用户认证与凭据安全，密码长度和复杂度约束直接影响系统安全性，应优先测试。"
  }
]
```

注意：只输出 JSON，不要输出其他内容。
```

## 变量定义

| 变量 | 类型 | 说明 |
|------|------|------|
| `{{STRUCTURED_JSON}}` | JSON 数组 | 结构化需求列表，每条含 `id`, `text`, `inputs`, `data_ranges`, `conditions`, `expected_actions`, `notes` |

## 输出 JSON Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "array",
  "items": {
    "type": "object",
    "required": ["requirement_id", "risk_score", "test_priority", "rationale"],
    "properties": {
      "requirement_id": {"type": "string"},
      "risk_score": {"type": "integer", "minimum": 1, "maximum": 10},
      "test_priority": {"type": "string", "enum": ["high", "medium", "low"]},
      "rationale": {"type": "string"}
    }
  }
}
```

## 示例

### 输入

```json
[
  {
    "id": "REQ-L01",
    "text": "用户名长度3-32，仅允许字母数字与下划线",
    "inputs": ["username"],
    "data_ranges": ["长度约束 3–32（字符）"],
    "conditions": ["仅允许字母数字与下划线"],
    "expected_actions": [],
    "notes": ""
  },
  {
    "id": "REQ-L03",
    "text": "连续5次登录失败后锁定账户30分钟",
    "inputs": ["username", "session"],
    "data_ranges": ["次数阈值 5 次", "时间窗口 30 分钟"],
    "conditions": ["存在失败/无效输入分支", "存在计数或阈值触发条件"],
    "expected_actions": ["账户锁定或访问被拒绝"],
    "notes": ""
  }
]
```

### 输出

```json
[
  {
    "requirement_id": "REQ-L01",
    "risk_score": 4,
    "test_priority": "medium",
    "rationale": "用户名格式校验属于一般性输入验证，不涉及安全敏感操作，但需覆盖边界值和非法字符。"
  },
  {
    "requirement_id": "REQ-L03",
    "risk_score": 9,
    "test_priority": "high",
    "rationale": "账户锁定机制涉及安全策略和会话状态管理，失败计数和锁定时长直接影响系统可用性与防暴力破解能力，应优先测试。"
  }
]
```

## 实现

- 提示词代码：`autotest_design/risk/llm_analyzer.py`
- 集成入口：`autotest_design/risk/analyzer.py` → `analyze_risks(structured, llm_config=None)`
- 回退逻辑：LLM 异常时自动降级到启发式评分
