# FR 5.0 — 测试预言合成 提示词

## 功能

为每个测试用例合成精确的预期结果（测试预言），使测试用例可执行、可验证。

## System Prompt

```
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
```

## User Prompt 模板

```
请为以下测试用例合成精确的预期结果。

关联的结构化需求：
{{STRUCTURED_JSON}}

测试用例：
{{CASE_JSON}}

请以 JSON 格式输出：
```json
{
  "case_id": "REQ-L01-EP-01",
  "expected": "系统返回200状态码，认证成功，页面跳转至用户首页"
}
```

注意：只输出 JSON，不要输出其他内容。
```

## 变量定义

| 变量 | 类型 | 说明 |
|------|------|------|
| `{{STRUCTURED_JSON}}` | JSON 数组 | 关联的结构化需求列表，每条含 `id`, `text`, `inputs`, `data_ranges`, `conditions`, `expected_actions` |
| `{{CASE_JSON}}` | JSON 对象 | 测试用例，含 `id`, `technique`, `title`, `steps`, `test_data`, `current_expected` |

## 输出 JSON Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["case_id", "expected"],
  "properties": {
    "case_id": {"type": "string"},
    "expected": {"type": "string"}
  }
}
```

## 示例

### 输入

关联需求：
```json
[
  {
    "id": "REQ-L01",
    "text": "用户名长度3-32，仅允许字母数字与下划线",
    "inputs": ["username"],
    "data_ranges": ["长度约束 3–32（字符）"],
    "conditions": ["仅允许字母数字与下划线"],
    "expected_actions": []
  }
]
```

测试用例：
```json
{
  "id": "REQ-L01-EP-01",
  "technique": "equivalence_partitioning",
  "title": "有效等价类-合法用户名登录",
  "steps": ["打开登录页", "输入用户名 test_user01", "输入密码 Pass1234", "点击登录"],
  "test_data": {"username": "test_user01", "password": "Pass1234"},
  "current_expected": ""
}
```

### 输出

```json
{
  "case_id": "REQ-L01-EP-01",
  "expected": "系统校验用户名格式合法（字母数字下划线，长度8符合3-32范围），认证流程继续。若密码正确则返回200状态码，页面跳转至用户首页；若密码错误则返回401状态码，提示"用户名或密码错误"。"
}
```

## 规则预言逻辑

当 LLM 未启用时，系统使用规则预言：

### 等价类划分
- **有效等价类**：`认证流程继续，系统返回成功响应或进入已登录态`
- **无效等价类**：`系统拒绝请求，返回明确的错误提示（格式错误/长度不符/非法字符）`
- **空值**：`系统提示必填字段不能为空`

### 边界值分析
- **长度边界**：根据 test_data 中的 username 长度判断：
  - `< min`：`长度校验失败：用户名长度不足 X 个字符`
  - `> max`：`长度校验失败：用户名长度超过 X 个字符`
  - `在范围内`：`长度校验通过，进入认证流程`
- **次数边界**：根据 fail_count 判断是否触发锁定
- **时间边界**：根据 idle_seconds 判断会话是否超时

### 决策表
- `决策表验证：每种条件组合的实际结果应与预期列一致`

## 实现

- 提示词代码：`autotest_design/oracle/llm_generator.py`
- 规则预言：`autotest_design/oracle/generator.py` → `_synthesize_rule_oracle()`
- 集成入口：`synthesize_oracle(case, structured, llm_config=None)` 或 `synthesize_oracles(cases, structured, llm_config=None)`
- 回退逻辑：**LLM 优先**；LLM 失败或输出仍泛化时保留黑盒 `expected`，再回退规则预言