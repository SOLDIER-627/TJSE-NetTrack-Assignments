# AutoTestDesign — 本人贡献说明、组员衔接与运行指南

本文档汇总：**当前负责人已完成的工作**、**与另一位同学的衔接接口**，以及 **如何在本地运行与验证**。作业全文摘录见 [`assignment.txt`](assignment.txt)，模块与 FR 对照见 [`MODULE_OWNERSHIP.md`](MODULE_OWNERSHIP.md)。

---

## 一、本人已完成的工作（登录系统场景）

目标被测应用为仓库内 **`target_app/login_system`**（登录模块）。工具侧实现侧重 **需求输入与解析 → 结构化 → 风险 → 黑盒 → 白盒建模**，以及 **演示用前端界面**。

### 1. FR 1.0 — 输入 / 解析

- **代码**：[`autotest_design/io/loaders.py`](../autotest_design/io/loaders.py)
- **能力**：从 **CSV**（表头支持 `id`/`text` 或 `description`）与 **纯文本**（`REQ-xxx: 描述` 或整行作为一条需求）加载为 `RawRequirement`。
- **前端**：支持粘贴内容与 **上传 `.txt`/`.csv` 等文件**，调用后端 `POST /api/pipeline/upload`。

### 2. FR 1.1 — 需求结构化

- **代码**：[`autotest_design/structuring/parser.py`](../autotest_design/structuring/parser.py)
- **能力**：基于规则与正则从中文/英文描述中抽取 **输入域**（如 username、password、email、session）、**数据范围**（长度区间、次数阈值、分钟数等）、**条件分支**与 **预期动作**，写入 `StructuredRequirement`。
- **导出**：结构化结果写入套件 JSON 字段 `structured_requirements`（见下文 JSON 结构）。

### 3. FR 2.0 — 风险分析与优先级排序

- **代码**：[`autotest_design/risk/analyzer.py`](../autotest_design/risk/analyzer.py)
- **能力**：对每条需求给出 **风险分（约 1–10）**、**测试优先级（high / medium / low）** 与 **文字依据**，便于测试计划与排序。

### 4. FR 3.0 — 黑盒测试设计

- **代码**：[`autotest_design/blackbox/generator.py`](../autotest_design/blackbox/generator.py)，技术枚举见 [`autotest_design/blackbox/techniques.py`](../autotest_design/blackbox/techniques.py)
- **能力**：自动组合生成至少三类技术：**等价类划分**、**边界值分析**、**决策表**（贴合 ISO 29119-4 常用方法）。针对用户名长度、登录失败锁定、会话超时、邮箱格式等有专门模板；其余需求走通用模板。
- **追溯**：用例字段 `traces_to_requirement_ids` 关联需求 ID。

### 5. FR 4.0 — 白盒测试建模

- **代码**：[`autotest_design/whitebox/model.py`](../autotest_design/whitebox/model.py)
- **能力**：提供登录子系统 **参考状态机**（如 `LoggedOut`、`LoggedIn`、`Locked`、`SessionExpired`）、**迁移表**及 **全状态覆盖** 的抽象测试序列（事件级蓝图），可与 `target_app/login_system` 对照扩展。

### 6. FR 7.0 — 套件优化（轻量实现）

- **代码**：[`autotest_design/optimize/suite_optimizer.py`](../autotest_design/optimize/suite_optimizer.py)
- **能力**：按关联需求的 **优先级与风险分** 对黑盒用例排序，便于先做高风险场景（非最小化集合算法，可与组员后续增强区分）。

### 7. 流水线与导出扩展

- **代码**：[`autotest_design/pipeline/orchestrator.py`](../autotest_design/pipeline/orchestrator.py)、[`autotest_design/export/json_export.py`](../autotest_design/export/json_export.py)、[`autotest_design/models/testcase_model.py`](../autotest_design/models/testcase_model.py)
- **能力**：端到端串联并在 JSON 中输出 **`structured_requirements`**、**`whitebox`**，以及原有 **`cases`**、**`risks`**；CSV 仍为每条用例一行（便于导入工具）。

### 8. 前端界面（演示与可用性）

- **代码**：[`frontend/src/App.tsx`](../frontend/src/App.tsx)、[`frontend/src/App.css`](../frontend/src/App.css)
- **能力**：分区展示 **结构化需求表**、**风险表**、**黑盒用例卡片**、**白盒状态机与序列**、**原始 JSON**；支持下载生成的 JSON/CSV。

---

## 二、与另一位同学的衔接点

另一位同学可专注于 **FR 5.0（测试预言）**、**FR 6.0（导出增强）**、**交互式审查（作业「主要内容」）** 及可选的更深层 **套件优化**：这些模块在仓库中已有占位或接口，与本阶段产出可直接对接。

| 衔接项 | 说明 | 推荐对接位置 |
|--------|------|----------------|
| **FR 5.0 测试预言** | 流水线已生成 `steps`、`test_data`、`expected`（部分为模板句）；可在不改变 `BlackBoxCase` 前提下，根据 `traces_to_requirement_ids` + 结构化字段批量生成或调用 LLM 填充 **`expected`**。 | [`autotest_design/oracle/`](../autotest_design/oracle/)、流水线中 `generate_blackbox` 之后 |
| **FR 6.0 导出** | 当前 JSON/CSV 已可用；可追加 Excel、自定义列、或合并风险/结构化列导出。 | [`autotest_design/export/`](../autotest_design/export/)、[`write_suite_json` / `write_suite_csv`](../autotest_design/export/) |
| **交互式审查** | `ReviewSession` 已有占位 API `apply_case_patch`；可将前端改为可编辑用例后 POST 回写，或导出中间 JSON 人工改后再导入。 | [`autotest_design/review/session.py`](../autotest_design/review/session.py)、[`frontend/`](../frontend/) |
| **套件最小化 / 高级优化** | 当前仅为按风险排序；若作业要求「最小化」或覆盖效率，可在 `optimize/` 扩展算法并仍输出 `TestSuiteArtifact`。 | [`autotest_design/optimize/suite_optimizer.py`](../autotest_design/optimize/suite_optimizer.py) |
| **白盒与源码对齐** | 参考 FSM 为课程演示用；若要与真实登录 API 一致，可改 `build_login_whitebox_model()` 或引入 [`_vendor_copies/llm_pipeline_tool.py`](../_vendor_copies/llm_pipeline_tool.py) 做源码级分析。 | [`autotest_design/whitebox/model.py`](../autotest_design/whitebox/model.py) |
| **契约稳定性** | 建议保持 **`run_pipeline` / `run_pipeline_from_string`** 与后端 **`POST /api/pipeline/run`** 入参不变；若改 JSON 顶层字段请同步前端 `App.tsx` 类型与下载逻辑。 | [`backend/main.py`](../backend/main.py)、[`orchestrator.py`](../autotest_design/pipeline/orchestrator.py) |

**套件 JSON 中与衔接最相关的字段（顶层）**：

- `structured_requirements`：每条需求的解析结果（输入、范围、条件、预期动作）。
- `risks`：`requirement_id`、`risk_score`、`test_priority`、`rationale`。
- `cases`：黑盒用例（`technique`、`steps`、`test_data`、`expected`、`traces_to_requirement_ids`）。
- `whitebox`：状态、迁移、`sequences`（白盒路径蓝图）。
- `meta`：如 `target_app: login_system` 等元数据。

---

## 三、如何运行（当前仓库）

以下均在 **项目根目录**（即包含 `backend/`、`frontend/`、`autotest_design/` 的目录，例如 `soft-test-assignment2`）下执行。

### 1. 环境准备

```powershell
cd <项目根目录>
pip install -r requirements.txt
# 可选：copy .env.example .env（若后续接入 API 密钥）

cd frontend
npm install
cd ..
```

> **说明**：若 Windows 下 `pip install -r requirements.txt` 因编码报错，请确保 `requirements.txt` 为 UTF-8；当前仓库已尽量使用 ASCII 注释以避免 GBK 解码问题。

### 2. 演示：前后端同时运行（推荐录屏）

**终端 1 — 后端（默认 http://127.0.0.1:8000）**

```powershell
cd <项目根目录>
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

或在项目根目录执行：

```powershell
powershell -File scripts/run_backend.ps1
```

**终端 2 — 前端（默认 http://127.0.0.1:5173）**

```powershell
cd <项目根目录>\frontend
npm run dev
```

浏览器打开 **http://127.0.0.1:5173** ：选择文本或 CSV 格式 → 粘贴需求或上传文件 → **运行流水线** → 在标签页中查看结构化 / 风险 / 黑盒 / 白盒，并可下载 JSON、CSV。开发模式下 Vite 将 **`/api` 代理到 8000**。

**常用 API**：

| 方法 | 路径 | 作用 |
|------|------|------|
| GET | `/api/health` | 健康检查 |
| POST | `/api/pipeline/run` | JSON 体：`content`, `mode`（`text` \| `csv`）, `suite_name` |
| POST | `/api/pipeline/upload` | 表单上传文件，`suite_name` 可为查询参数 |
| GET | `/api/artifacts/download/{suite_name}/{json\|csv}` | 下载生成物 |

生成文件默认落在项目根目录 **`out/web/`**（与后端实现一致）。

### 3. 命令行跑流水线（不启动浏览器）

```powershell
cd <项目根目录>
python -m autotest_design run --input data/sample_requirements.csv --out out --name demo
```

将在 `out/` 生成 `demo.json`、`demo.csv` 及 `demo_review_snapshot.json`。

### 4. 运行自动化测试（工具仓库）

```powershell
cd <项目根目录>
python -m pytest tests -v
```

也可使用：`python scripts/run_tests.py`。

### 5. 运行被测应用 login_system 自带测试

```powershell
cd <项目根目录>
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
python -m pytest target_app/tests -v
```

### 6. 前端生产构建（可选）

```powershell
cd <项目根目录>\frontend
npm run build
```

---

## 四、参考与作业依据

- 作业要求摘录：[`docs/assignment.txt`](assignment.txt)
- 模块分工表：[`docs/MODULE_OWNERSHIP.md`](MODULE_OWNERSHIP.md)
- 课程示例仓库（基金等项目，仅供 UI/信息架构参考）：[tongji-software-testing](https://github.com/summerapril5/tongji-software-testing)

---

*文档版本：与当前仓库实现同步；若流水线或 API 有变更，请同步更新本节「如何运行」与「衔接点」表格。*
