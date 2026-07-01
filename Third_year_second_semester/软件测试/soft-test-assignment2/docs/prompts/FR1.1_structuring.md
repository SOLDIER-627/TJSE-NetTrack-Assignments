# FR 1.1 — 需求结构化 提示词

## 功能

从需求文本中提取结构化信息：输入字段、数据范围、条件约束、预期动作。

## System Prompt

```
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
```

## User Prompt 模板

```
请分析以下需求，提取结构化信息。

需求列表：
{{REQUIREMENTS_JSON}}

请以 JSON 数组格式输出，每个元素对应一条需求，格式如下：
```json
[
  {
    "id": "REQ-L01",
    "input_fields": [{"name": "用户名", "type": "string"}],
    "data_ranges": [{"field": "用户名", "min": 3, "max": 32, "min_inclusive": true, "max_inclusive": true}],
    "conditions": ["仅允许字母数字与下划线"],
    "expected_actions": [],
    "notes": ""
  }
]
```

注意：只输出 JSON，不要输出其他内容。
```

## 变量定义

| 变量 | 类型 | 说明 |
|------|------|------|
| `{{REQUIREMENTS_JSON}}` | JSON 数组 | 需求列表，每条含 `id` 和 `text` |

## 输出 JSON Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "array",
  "items": {
    "type": "object",
    "required": ["id", "input_fields", "data_ranges", "conditions", "expected_actions", "notes"],
    "properties": {
      "id": {"type": "string"},
      "input_fields": {
        "type": "array",
        "items": {
          "type": "object",
          "properties": {
            "name": {"type": "string"},
            "type": {"enum": ["string", "integer", "float", "boolean", "datetime"]}
          }
        }
      },
      "data_ranges": {
        "type": "array",
        "items": {
          "type": "object",
          "properties": {
            "field": {"type": "string"},
            "min": {"type": ["number", "null"]},
            "max": {"type": ["number", "null"]},
            "min_inclusive": {"type": "boolean", "default": true},
            "max_inclusive": {"type": "boolean", "default": true}
          }
        }
      },
      "conditions": {"type": "array", "items": {"type": "string"}},
      "expected_actions": {"type": "array", "items": {"type": "string"}},
      "notes": {"type": "string"}
    }
  }
}
```

## 示例

### 输入

```json
[
  {"id": "REQ-L01", "text": "用户名长度3-32，仅允许字母数字与下划线"},
  {"id": "REQ-L02", "text": "密码长度8-128，必须包含大小写字母和数字"}
]
```

### 输出

```json
[
  {
    "id": "REQ-L01",
    "input_fields": [{"name": "用户名", "type": "string"}],
    "data_ranges": [{"field": "用户名", "min": 3, "max": 32, "min_inclusive": true, "max_inclusive": true}],
    "conditions": ["仅允许字母数字与下划线"],
    "expected_actions": [],
    "notes": ""
  },
  {
    "id": "REQ-L02",
    "input_fields": [{"name": "密码", "type": "string"}],
    "data_ranges": [{"field": "密码", "min": 8, "max": 128, "min_inclusive": true, "max_inclusive": true}],
    "conditions": ["必须包含大写字母", "必须包含小写字母", "必须包含数字"],
    "expected_actions": [],
    "notes": ""
  }
]
```

## 实现

- 提示词代码：`autotest_design/structuring/llm_parser.py`
- 集成入口：`autotest_design/structuring/parser.py` → `structure_requirements(raw, llm_config=None)`
- 回退逻辑：LLM 异常时自动降级到正则匹配
