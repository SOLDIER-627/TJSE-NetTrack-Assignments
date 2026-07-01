# AI 驱动模块使用指南

本文档详细说明 AutoTestDesign 工具中 AI（大语言模型）的使用方式，包括配置方法、各模块的提示词设计原则、输入输出格式以及调用流程。

---

## 目录

1. [概述](#概述)
2. [LLM 配置](#llm-配置)
3. [调用架构](#调用架构)
4. [各模块 AI 使用说明](#各模块-ai-使用说明)
   - [FR 1.1 需求结构化](#fr-11-需求结构化)
   - [FR 2.0 风险分析](#fr-20-风险分析)
   - [FR 3.0 黑盒用例生成](#fr-30-黑盒用例生成)
   - [FR 5.0 测试预言合成](#fr-50-测试预言合成)
   - [FR 6.0 交互式审查建议](#fr-60-交互式审查建议)
5. [提示词设计原则](#提示词设计原则)
6. [回退机制](#回退机制)
7. [日志与调试](#日志与调试)

---

## 概述

AutoTestDesign 工具采用 **AI 优先、规则回退** 的设计模式：

- **AI 模式**：当配置了有效的 LLM API 时，系统使用大语言模型进行智能分析
- **规则模式**：当 LLM 未配置或调用失败时，系统自动降级到基于规则的启发式算法

这种设计确保了工具在各种环境下都能正常工作，同时充分利用 AI 的能力提升输出质量。

### 支持的 LLM 服务

工具使用 OpenAI 兼容协议，支持：
- OpenAI GPT 系列（gpt-4o, gpt-4-turbo 等）
- 国产大模型（讯飞星火、通义千问、智谱 GLM 等）
- 本地部署模型（Ollama, vLLM 等）
- 任何 OpenAI 兼容的 API 服务

---

## LLM 配置

### 配置文件

在项目根目录创建 `.env` 文件（可从 `.env.example` 复制）：

```bash
# 必需：API 密钥
LLM_API_KEY=your-api-key-here

# 可选：API 地址（默认 OpenAI 官方）
LLM_BASE_URL=https://api.openai.com/v1

# 可选：模型名称（默认 gpt-4o）
LLM_MODEL=gpt-4o
```

### 配置优先级

系统按以下优先级读取配置：

1. 环境变量 `LLM_API_KEY` / `OPENAI_API_KEY`
2. `.env` 文件中的配置
3. 默认值（如果无配置，则使用规则模式）

### 命令行控制

```bash
# 使用 LLM 增强（默认）
python -m autotest_design run -i requirements.csv -o output/

# 禁用 LLM，强制使用规则模式
python -m autotest_design run -i requirements.csv -o output/ --no-llm
```

---

## 调用架构

### 核心组件

```
autotest_design/
├── llm/
│   ├── config.py      # 配置解析
│   ├── client.py      # API 客户端
│   ├── json_parse.py  # JSON 提取工具
│   └── logger.py      # 日志记录
├── structuring/
│   ├── parser.py      # 入口（LLM + 规则回退）
│   └── llm_parser.py  # LLM 实现
├── risk/
│   ├── analyzer.py    # 入口
│   └── llm_analyzer.py
├── blackbox/
│   ├── generator.py   # 入口
│   └── llm_generator.py
├── oracle/
│   ├── generator.py   # 入口
│   └── llm_generator.py
└── review/
    ├── session.py     # 入口
    └── llm_suggest.py
```

### 调用流程

```
┌─────────────────────────────────────────────────────────────┐
│                      Pipeline Orchestrator                   │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│  resolve_llm_config() → LLMConfig or None                   │
└─────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        ▼                     ▼                     ▼
┌───────────────┐    ┌───────────────┐    ┌───────────────┐
│ FR 1.1 结构化  │    │ FR 2.0 风险   │    │ FR 3.0 黑盒   │
│               │    │               │    │               │
│ LLM → 规则回退 │    │ LLM → 规则回退 │    │ LLM → 规则回退 │
└───────────────┘    └───────────────┘    └───────────────┘
```

### LLM Client 接口

```python
from autotest_design.llm.client import LLMClient
from autotest_design.llm.config import LLMConfig

config = LLMConfig(
    api_key="your-key",
    base_url="https://api.openai.com/v1",
    model="gpt-4o"
)

client = LLMClient(config)

# 发送请求并获取原始响应
response = client.chat(
    system="你是一位专业的测试工程师...",
    user="请分析以下需求...",
    temperature=0.2,
    max_tokens=4096
)

# 发送请求并自动解析 JSON
result = client.chat_json(
    system="...",
    user="...",
    temperature=0.1
)
# result 为 dict 或 list
```

---

## 各模块 AI 使用说明

### FR 1.1 需求结构化

**功能**：从原始需求文本中提取结构化信息。

**入口**：`autotest_design/structuring/parser.py` → `structure_requirements()`

**LLM 实现**：`autotest_design/structuring/llm_parser.py` → `structure_requirements_llm()`

#### 输入格式

```python
# 原始需求列表
raw_requirements = [
    {"id": "REQ-001", "text": "用户名长度3-32字符，仅允许字母数字与下划线"},
    {"id": "REQ-002", "text": "密码长度8-128字符，必须包含大小写字母和数字"}
]
```

#### 输出格式

```python
# 结构化需求列表
structured_requirements = [
    StructuredRequirement(
        id="REQ-001",
        text="用户名长度3-32字符，仅允许字母数字与下划线",
        inputs=["username"],
        data_ranges=["长度约束 3–32（字符）"],
        conditions=["仅允许字母数字与下划线"],
        expected_actions=[],
        notes=""
    ),
    # ...
]
```

#### LLM 输出 JSON Schema

```json
[
  {
    "id": "REQ-001",
    "input_fields": [{"name": "用户名", "type": "string"}],
    "data_ranges": [{"field": "用户名", "min": 3, "max": 32}],
    "conditions": ["仅允许字母数字与下划线"],
    "expected_actions": [],
    "notes": ""
  }
]
```

#### 提示词设计要点

- **角色定义**：专业的软件需求工程师
- **任务说明**：提取输入字段、数据范围、条件约束、预期动作
- **规则约束**：数据类型推断规则、边界值提取规则
- **输出格式**：JSON 数组，每个元素对应一条需求

详细提示词见：`docs/prompts/FR1.1_structuring.md`

---

### FR 2.0 风险分析

**功能**：评估每条需求的测试风险和优先级。

**入口**：`autotest_design/risk/analyzer.py` → `analyze_risks()`

**LLM 实现**：`autotest_design/risk/llm_analyzer.py` → `analyze_risks_llm()`

#### 输入格式

```python
# 结构化需求列表
structured = [...]  # 来自 FR 1.1
```

#### 输出格式

```python
# 风险记录列表
risks = [
    RiskRecord(
        requirement_id="REQ-001",
        risk_score=7.0,
        test_priority="high",
        rationale="涉及用户认证入口，属于安全性关键功能..."
    ),
    # ...
]
```

#### LLM 输出 JSON Schema

```json
[
  {
    "requirement_id": "REQ-001",
    "risk_score": 7,
    "test_priority": "high",
    "rationale": "涉及用户认证入口，属于安全性关键功能..."
  }
]
```

#### 风险评分规则

| 评分范围 | 优先级 | 典型场景 |
|---------|--------|---------|
| 7-10 | high | 认证、凭据、会话、加密、资金操作 |
| 4-6 | medium | 一般功能、输入校验、业务逻辑 |
| 1-3 | low | 简单展示、静态内容 |

详细提示词见：`docs/prompts/FR2.0_risk_analysis.md`

---

### FR 3.0 黑盒用例生成

**功能**：使用等价类划分、边界值分析、决策表技术生成测试用例。

**入口**：`autotest_design/blackbox/generator.py` → `generate_blackbox()`

**LLM 实现**：`autotest_design/blackbox/llm_generator.py` → `generate_blackbox_llm()`

#### 输入格式

```python
# 结构化需求 + 风险评估
structured = [...]  # 来自 FR 1.1
risks = [...]       # 来自 FR 2.0
```

#### 输出格式

```python
# 测试用例列表
cases = [
    BlackBoxCase(
        id="REQ-001-BV-01",
        technique="boundary_value_analysis",
        title="边界值-用户名长度=3（下界，有效）",
        steps=["打开登录页", "输入3字符用户名 abc", "点击登录"],
        test_data={"username": "abc", "password": "Pass1234"},
        expected="长度校验通过，认证流程继续",
        traces_to_requirement_ids=["REQ-001"]
    ),
    # ...
]
```

#### LLM 输出 JSON Schema

```json
[
  {
    "id": "REQ-001-BV-01",
    "technique": "boundary_value_analysis",
    "title": "边界值-用户名长度=3（下界，有效）",
    "steps": ["步骤1", "步骤2"],
    "test_data": {"username": "abc"},
    "expected": "长度校验通过",
    "traces_to_requirement_ids": ["REQ-001"]
  }
]
```

#### 测试技术说明

| 技术 | 适用场景 | 用例数量估算 |
|------|---------|-------------|
| 等价类划分 | 所有需求 | 每个等价类 1-2 个 |
| 边界值分析 | 有数值范围的需求 | 每个边界 2-4 个 |
| 决策表 | 多条件组合的需求 | 条件组合数 |

#### 后处理逻辑

LLM 生成的边界值用例会经过 `_fix_boundary_expected()` 函数自动修正预期结果，确保：
- 有效边界值 → 预期"校验通过"
- 无效边界值 → 预期"校验失败"

详细提示词见：`docs/prompts/FR3.0_blackbox_generation.md`

---

### FR 5.0 测试预言合成

**功能**：为测试用例合成精确的预期结果。

**入口**：`autotest_design/oracle/generator.py` → `synthesize_oracles()`

**LLM 实现**：`autotest_design/oracle/llm_generator.py` → `synthesize_oracle_llm()`

#### 输入格式

```python
# 测试用例 + 关联需求
case = BlackBoxCase(...)  # 待处理的用例
structured = [...]         # 关联的需求
```

#### 输出格式

```python
# 更新后的测试用例
case.expected = "系统返回200状态码，认证成功，页面跳转至用户首页"
```

#### LLM 输出 JSON Schema

```json
{
  "case_id": "REQ-001-EP-01",
  "expected": "系统返回200状态码，认证成功，页面跳转至用户首页"
}
```

#### 预期结果要求

- 具体且可验证（包含状态码、页面跳转、错误提示等）
- 与测试数据一致
- 与需求约束一致
- 区分成功和失败场景

详细提示词见：`docs/prompts/FR5.0_oracle_synthesis.md`

---

### FR 6.0 交互式审查建议

**功能**：分析测试套件的完整性和质量，提供改进建议。

**入口**：`autotest_design/review/session.py` → `ReviewSession`

**LLM 实现**：`autotest_design/review/llm_suggest.py` → `get_review_suggestions()`

#### 输入格式

```python
# 需求 + 风险 + 测试用例
requirements = [...]
risks = [...]
cases = [...]
```

#### 输出格式

```python
{
    "suggestions": [
        {
            "type": "coverage_gap",
            "target_id": "REQ-001",
            "description": "该需求缺少边界值测试用例",
            "severity": "high"
        }
    ],
    "overall_assessment": "测试套件整体覆盖较好，但建议补充边界值测试..."
}
```

#### 建议类型

| 类型 | 说明 |
|------|------|
| coverage_gap | 覆盖率缺口 |
| technique_issue | 测试技术使用问题 |
| data_issue | 测试数据问题 |
| expected_issue | 预期结果问题 |
| other | 其他建议 |

详细提示词见：`docs/prompts/review_suggestions.md`

---

## 提示词设计原则

### 1. 结构化设计

每个提示词包含以下部分：

```
┌─────────────────────────────────────┐
│  System Prompt                      │
│  ├── 角色定义                        │
│  ├── 任务说明                        │
│  ├── 规则约束                        │
│  └── 输出格式要求                    │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│  User Prompt Template               │
│  ├── 具体任务描述                    │
│  ├── 输入数据（占位符）              │
│  ├── 生成要求                        │
│  └── 示例（可选）                    │
└─────────────────────────────────────┘
```

### 2. 占位符转义

提示词模板使用 Python `.format()` 方法填充数据。模板中的 JSON 示例必须转义花括号：

```python
# 错误：未转义的花括号会被当作占位符
USER_PROMPT = """
输出格式：
{
  "id": "REQ-001"
}
"""

# 正确：转义后的花括号
USER_PROMPT = """
输出格式：
{{
  "id": "REQ-001"
}}
"""
```

### 3. 输出格式约束

- 要求 LLM 只输出 JSON，不要输出其他内容
- 使用 `client.chat_json()` 自动解析 JSON
- 设计 JSON Schema 确保输出结构一致

### 4. 温度参数选择

| 模块 | 温度 | 原因 |
|------|------|------|
| 需求结构化 | 0.1 | 需要精确提取 |
| 风险分析 | 0.1 | 需要一致性评分 |
| 黑盒用例生成 | 0.2 | 需要一定创造性 |
| 测试预言 | 0.1 | 需要精确描述 |
| 审查建议 | 0.2 | 需要分析能力 |

---

## 回退机制

### 自动回退

每个模块都实现了自动回退机制：

```python
def generate_blackbox(structured, risks, llm_config=None):
    """FR 3.0: 黑盒用例生成。LLM 优先，异常时回退到模板。"""
    if llm_config is not None:
        try:
            from autotest_design.blackbox.llm_generator import generate_blackbox_llm
            return generate_blackbox_llm(structured, risks, llm_config)
        except Exception as e:
            # 记录 LLM 失败，回退到模板
            logger.log(
                category=LogCategory.PIPELINE,
                level=LogLevel.WARNING,
                message=f"LLM 黑盒用例生成失败，回退到模板: {e}",
            )
    return _generate_blackbox_template(structured, risks)
```

### 回退场景

| 场景 | 行为 |
|------|------|
| 未配置 LLM_API_KEY | 直接使用规则模式 |
| LLM API 调用失败 | 记录警告，回退到规则模式 |
| LLM 返回无效 JSON | 记录警告，回退到规则模式 |
| 用户指定 --no-llm | 直接使用规则模式 |

---

## 日志与调试

### 日志文件

所有 LLM 相关日志记录在 `llm.log` 文件中：

```json
{
  "timestamp": "2026-05-13T20:10:42.708562",
  "category": "llm_request",
  "level": "info",
  "message": "LLM 请求: model=gpt-4o, temperature=0.1",
  "duration_ms": null,
  "model": "gpt-4o",
  "tokens_used": null,
  "request_id": "req_xxx",
  "details": {
    "system_prompt_preview": "...",
    "user_prompt_preview": "..."
  }
}
```

### 日志类别

| 类别 | 说明 |
|------|------|
| pipeline | 流水线状态 |
| llm_request | LLM 请求 |
| llm_response | LLM 响应 |
| llm_error | LLM 错误 |

### 调试技巧

1. **查看请求内容**：检查 `llm.log` 中的 `system_prompt_preview` 和 `user_prompt_preview`
2. **检查响应格式**：查看 `response_preview` 确认 LLM 输出格式
3. **分析错误原因**：查看 `llm_error` 类别的日志

---

## 附录：提示词文件位置

所有提示词的详细设计文档位于 `docs/prompts/` 目录：

| 文件 | 对应模块 |
|------|---------|
| FR1.1_structuring.md | 需求结构化 |
| FR2.0_risk_analysis.md | 风险分析 |
| FR3.0_blackbox_generation.md | 黑盒用例生成 |
| FR5.0_oracle_synthesis.md | 测试预言合成 |
| review_suggestions.md | 交互式审查建议 |

---

## 版本历史

| 版本 | 日期 | 说明 |
|------|------|------|
| 1.0 | 2026-05-13 | 初始版本 |
