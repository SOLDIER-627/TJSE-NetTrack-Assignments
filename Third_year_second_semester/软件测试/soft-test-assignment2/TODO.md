# AutoTestDesign — 任务清单（LLM 集成版）

> 作业要求：提交 **AI 驱动的 AutoTestDesign 工具，包括源代码、提示词、设置说明（README）和演示视频**
> LLM 配置：统一使用一个 API Key，配置在 `.env` 中（OpenAI 兼容协议）

---

## 功能需求完成状态

| FR | 功能 | 状态 | AI 驱动 | 说明 |
|----|------|------|---------|------|
| FR 1.0 | 输入/解析 | ✅ | — | CSV、纯文本、文件导入 |
| FR 1.1 | 需求结构化 | ✅ | ✅ | LLM 提取 inputs/data_ranges/conditions/expected_actions |
| FR 2.0 | 风险分析 | ✅ | ✅ | LLM 评估 risk_score/test_priority/rationale |
| FR 3.0 | 黑盒测试设计 | ✅ | ✅ | LLM 生成等价类/边界值/决策表用例 |
| FR 4.0 | 白盒测试建模 | ✅ | — | 状态机模型 + 覆盖序列（算法实现） |
| FR 5.0 | 测试预言 | ✅ | ✅ | 规则预言 + LLM 增强 |
| FR 6.0 | 输出与导出 | ✅ | — | JSON/CSV 导出，适合导入测试管理工具 |
| FR 7.0 | 测试套件优化 | ✅ | — | 按风险优先级排序用例 |
| 交互式审查 | 覆盖项/策略/用例 CRUD | ✅ | ✅ | LLM 改进建议 |

---

## P0: 共享 LLM 基础设施 ✅

- [x] **新建 `autotest_design/llm/` 子包**
  - [x] `__init__.py` — 导出 `LLMClient`, `LLMConfig`, `resolve_llm_config`
  - [x] `config.py` — `LLMConfig` dataclass + `resolve_llm_config(dotenv_path)` → `LLMConfig | None`
  - [x] `client.py` — `LLMClient.chat(system, user) → str` + `LLMClient.chat_json(system, user) → dict`
  - [x] `json_parse.py` — `extract_first_json_block()` + `parse_json_like_payload()`
- [x] **创建 `.env`** — 已配置 API Key / Base URL / Model（讯飞 Maas）
- [x] **更新 `.env.example`** — 已添加配置说明和示例
- [x] **`.gitignore` 已包含 `.env`** — 不会被提交

---

## P1: FR 1.1 需求结构化 — LLM 增强 ✅

- [x] **新建 `autotest_design/structuring/llm_parser.py`**
- [x] **修改 `autotest_design/structuring/parser.py`** — LLM 优先 + 正则回退
- [x] **编写提示词文档 `docs/prompts/FR1.1_structuring.md`**

---

## P2: FR 2.0 风险分析 — LLM 增强 ✅

- [x] **新建 `autotest_design/risk/llm_analyzer.py`**
- [x] **修改 `autotest_design/risk/analyzer.py`** — LLM 优先 + 启发式回退
- [x] **编写提示词文档 `docs/prompts/FR2.0_risk_analysis.md`**

---

## P3: FR 3.0 黑盒用例生成 — LLM 增强 ✅

- [x] **新建 `autotest_design/blackbox/llm_generator.py`**
- [x] **修改 `autotest_design/blackbox/generator.py`** — LLM 优先 + 模板回退
- [x] **编写提示词文档 `docs/prompts/FR3.0_blackbox_generation.md`**

---

## P4: FR 5.0 测试预言 — 实现 ✅

- [x] **实现规则预言 `autotest_design/oracle/generator.py`**
- [x] **新建 `autotest_design/oracle/llm_generator.py`**
- [x] **编写提示词文档 `docs/prompts/FR5.0_oracle_synthesis.md`**

---

## P5: 流水线集成 ✅

- [x] **修改 `autotest_design/pipeline/orchestrator.py`** — `use_llm` 参数 + 预言步骤
- [x] **修改 `autotest_design/cli.py`** — `--no-llm` 参数

---

## P6: 交互式审查 — 实现 ✅

- [x] **修改 `autotest_design/review/session.py`** — CoverageItem/TestStrategy CRUD
- [x] **新建 `autotest_design/review/llm_suggest.py`**
- [x] **编写提示词文档 `docs/prompts/review_suggestions.md`**

---

## P7: 后端 API 扩展 ✅

- [x] **修改 `backend/main.py`** — `use_llm` 参数 + 7 个审查 API 端点

---

## P8: 前端审查界面 ✅

- [x] **使用 react-router-dom 实现页面路由**
- [x] **创建页面组件** — InputPage/OverviewPage/StructuredPage/RiskPage/BlackboxPage/WhiteboxPage/ReviewPage/JsonPage
- [x] **审查页面功能** — 用例编辑/删除/AI建议

---

## P9: 提示词文档 ✅

- [x] `docs/prompts/FR1.1_structuring.md`
- [x] `docs/prompts/FR2.0_risk_analysis.md`
- [x] `docs/prompts/FR3.0_blackbox_generation.md`
- [x] `docs/prompts/FR5.0_oracle_synthesis.md`
- [x] `docs/prompts/review_suggestions.md`

---

## P10: 日志模块 ✅

- [x] **新建 `autotest_design/llm/logger.py`** — 线程安全的内存日志管理器
- [x] **修改 `autotest_design/llm/client.py`** — 集成日志记录
- [x] **修改 `backend/main.py`** — 添加日志 API 端点（查询/统计/清空）
- [x] **新建 `frontend/src/pages/LogsPage.tsx`** — 日志查看页面
- [x] **新建 `frontend/src/pages/LogsPage.css`** — 日志页面样式
- [x] **修改 `frontend/src/App.tsx`** — 添加日志路由
- [x] **修改 `frontend/src/components/Layout.tsx`** — 添加日志导航项

---

## P11: 提示词质量优化 ✅

- [x] **优化黑盒用例生成提示词** — 解决边界值预期结果错误问题
  - [x] 明确有效边界值（min, min+1, max-1, max）→ 预期成功
  - [x] 明确无效边界值（min-1, max+1）→ 预期失败
  - [x] 禁止使用 "min_value"、"max_value"、"representative" 等占位符
  - [x] 要求 test_data 使用具体值（如 "abc"、"ab"、"a_very_long_username_that_is_32ch"）
  - [x] 更新 `docs/prompts/FR3.0_blackbox_generation.md` 文档

---

## 验证清单

- [x] 无 LLM 模式（`--no-llm`）行为与当前一致
- [x] LLM 模式输出 AI 增强结果，meta 中 `llm_used=true`
- [x] 错误 API Key 自动降级到规则模式，不报错
- [x] 前后端联调：粘贴需求 → 生成分析 → 审查标签页 → 编辑用例 → LLM 建议
- [x] `docs/prompts/` 下每个文件可独立阅读

---
