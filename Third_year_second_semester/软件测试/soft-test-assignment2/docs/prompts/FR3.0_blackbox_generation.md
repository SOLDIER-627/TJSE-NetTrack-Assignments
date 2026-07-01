# FR 3.0 — 黑盒用例生成 提示词

## 功能

根据结构化需求和风险评估，使用等价类划分、边界值分析、决策表三种黑盒测试技术生成测试用例。

## System Prompt

```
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
6. 预期结果使用模糊表述（如"系统正常响应"）
```

## User Prompt 模板

```
请根据以下结构化需求和风险评估，生成黑盒测试用例。

结构化需求列表：
{{STRUCTURED_JSON}}

风险评估列表：
{{RISK_JSON}}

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
  {
    "id": "REQ-002-BV-01",
    "technique": "boundary_value_analysis",
    "title": "边界值-密码长度=8（下界，有效）",
    "steps": ["输入用户名 testuser", "输入8字符密码 Pass123!", "提交"],
    "test_data": { "username": "testuser", "password": "Pass123!" },
    "expected": "密码长度校验通过，继续认证流程",
    "traces_to_requirement_ids": ["REQ-002"]
  },
  {
    "id": "REQ-002-BV-02",
    "technique": "boundary_value_analysis",
    "title": "边界值-密码长度=7（低于下界，无效）",
    "steps": ["输入用户名 testuser", "输入7字符密码 Pass12!", "提交"],
    "test_data": { "username": "testuser", "password": "Pass12!" },
    "expected": "密码长度校验失败，提示密码长度至少8个字符",
    "traces_to_requirement_ids": ["REQ-002"]
  },
  {
    "id": "REQ-002-BV-03",
    "technique": "boundary_value_analysis",
    "title": "边界值-密码长度=128（上界，有效）",
    "steps": ["输入用户名 testuser", "输入128字符密码", "提交"],
    "test_data": { "username": "testuser", "password": "VeryLongPassword123!...(共128字符)" },
    "expected": "密码长度校验通过，继续认证流程",
    "traces_to_requirement_ids": ["REQ-002"]
  },
  {
    "id": "REQ-002-BV-04",
    "technique": "boundary_value_analysis",
    "title": "边界值-密码长度=129（超过上界，无效）",
    "steps": ["输入用户名 testuser", "输入129字符密码", "提交"],
    "test_data": { "username": "testuser", "password": "VeryLongPassword123!...(共129字符)" },
    "expected": "密码长度校验失败，提示密码长度不超过128个字符",
    "traces_to_requirement_ids": ["REQ-002"]
  }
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

只输出 JSON 数组，不要输出其他内容。
```

## 变量定义

| 变量 | 类型 | 说明 |
|------|------|------|
| `{{STRUCTURED_JSON}}` | JSON 数组 | 结构化需求列表，每条含 `id`, `text`, `inputs`, `data_ranges`, `conditions`, `expected_actions`, `notes` |
| `{{RISK_JSON}}` | JSON 数组 | 风险评估列表，每条含 `requirement_id`, `risk_score`, `test_priority`, `rationale` |

## 输出 JSON Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "array",
  "items": {
    "type": "object",
    "required": ["id", "technique", "title", "steps", "test_data", "expected", "traces_to_requirement_ids"],
    "properties": {
      "id": {"type": "string"},
      "technique": {"type": "string", "enum": ["equivalence_partitioning", "boundary_value_analysis", "decision_table"]},
      "title": {"type": "string"},
      "steps": {"type": "array", "items": {"type": "string"}},
      "test_data": {"type": "object"},
      "expected": {"type": "string"},
      "traces_to_requirement_ids": {"type": "array", "items": {"type": "string"}}
    }
  }
}
```

## 提示词优化说明

### v2.0 优化内容（2026-05-13）

针对 AI 改进建议中发现的问题，进行了以下优化：

#### 1. 强化预期结果正确性

**问题**：LLM 生成了"有效边界值预期失败"的错误

**优化**：
- 在核心原则中标注"（必须严格遵守）"
- 明确标注"这是最重要的规则！"
- 添加边界值预期结果对照表
- 提供具体的预期结果模板

#### 2. 禁止模糊表述

**问题**：预期结果如"系统按业务规则处理"不够具体

**优化**：
- 明确列出禁止的模糊表述
- 提供正确的预期结果格式示例
- 要求预期结果包含可观察的系统行为

#### 3. 决策表覆盖要求

**问题**：决策表缺少异常场景

**优化**：
- 明确要求必须包含：正常成功场景、权限不足场景、前置条件不满足场景
- 在生成要求中单独列出决策表用例的要求

#### 4. 边界值分析完整性

**问题**：某些字段未生成边界值用例

**优化**：
- 明确要求"必须为每个有数值范围的字段生成边界值用例"
- 添加完整的边界值示例（包含上界和下界的有效/无效用例）

## 后处理逻辑

LLM 生成的边界值用例可能存在预期结果错误，系统会进行自动修正：

### `_fix_boundary_expected()` 函数

根据 `test_data` 中的实际值与需求定义的 `data_ranges` 对比，自动修正预期结果：

1. **长度边界**：
   - `value < min` → "长度校验失败，提示至少 X 个字符"
   - `value > max` → "长度校验失败，提示不超过 X 个字符"
   - `min <= value <= max` → "长度校验通过，认证流程继续"

2. **次数边界**（如失败次数）：
   - `fail_count < threshold` → "未达锁定阈值，可继续尝试登录"
   - `fail_count >= threshold` → "账户锁定生效，拒绝登录，需等待解锁"

3. **时间边界**（如会话超时）：
   - `idle_seconds <= max` → "会话仍有效，可正常访问受保护资源"
   - `idle_seconds > max` → "会话已超时，需重新认证"

### 智能字段映射

系统会根据测试数据字段名自动查找对应的需求约束：
- `username_length` → 查找用户名长度约束
- `password_sample` → 查找密码长度约束
- `idle_seconds` → 查找超时约束

## 实现

- 提示词代码：`autotest_design/blackbox/llm_generator.py`
- 后处理函数：`autotest_design/blackbox/llm_generator.py` → `_fix_boundary_expected()`
- 集成入口：`autotest_design/blackbox/generator.py` → `generate_blackbox(structured, risks, llm_config=None)`
- 回退逻辑：LLM 异常时自动降级到模板生成
- LLM 参数：`temperature=0.2`, `max_tokens=32768`（黑盒用例生成需要大量输出）