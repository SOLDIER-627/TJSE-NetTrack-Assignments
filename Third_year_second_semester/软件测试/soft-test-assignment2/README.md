# AutoTestDesign — AI 驱动的智能测试设计工具

同济大学软件测试课程期末项目。一个基于大语言模型（LLM）的自动化测试设计工具，支持需求结构化分析、风险评估、黑盒/白盒测试用例生成、测试预言合成和交互式审查。

## 功能特性

### 核心功能（AI 驱动）

| 功能 | 描述 | AI 增强 |
|------|------|---------|
| **FR 1.0 输入/解析** | 支持 CSV、TXT、JSON、文件导入需求 | — |
| **FR 1.1 需求结构化** | 从原始文本提取输入字段、数据范围、条件约束、预期动作 | ✅ LLM 提取 |
| **FR 2.0 风险分析** | 为每条需求评估风险评分(1-10)和测试优先级(高/中/低) | ✅ LLM 评估 |
| **FR 3.0 黑盒测试设计** | 自动生成等价类划分、边界值分析、决策表测试用例 | ✅ LLM 生成 |
| **FR 4.0 白盒测试建模** | 状态机模型 + 全状态覆盖测试序列 | 算法实现 |
| **FR 5.0 测试预言** | 为测试用例合成精确的预期结果 | ✅ LLM 合成 |
| **FR 6.0 输出与导出** | JSON/CSV 格式导出，适合导入测试管理工具 | — |
| **FR 7.0 测试套件优化** | 按风险优先级对测试用例排序 | 算法实现 |
| **交互式审查** | 覆盖项/策略/用例的 CRUD，AI 改进建议 | ✅ LLM 建议 |

### 技术架构

```
┌─────────────────────────────────────────────────────────────┐
│                      Frontend (React + Vite)                 │
│  需求输入 → 总览仪表盘 → 结构化 → 风险 → 黑盒 → 白盒 → 审查  │
└─────────────────────────────────────────────────────────────┘
                              ↓ REST API
┌─────────────────────────────────────────────────────────────┐
│                      Backend (FastAPI)                       │
│  /api/pipeline/run  /api/review/*  /api/logs  /api/artifacts│
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    AutoTestDesign Core                       │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐       │
│  │Structuring│ │  Risk   │ │ Blackbox │ │  Oracle  │       │
│  │  (LLM)   │ │  (LLM)  │ │  (LLM)   │ │  (LLM)   │       │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘       │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐       │
│  │ Whitebox │ │ Optimize │ │  Export  │ │  Review  │       │
│  │(Algorithm)│ │(Algorithm)│ │(JSON/CSV)│ │  (LLM)   │       │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘       │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    LLM Client (OpenAI 兼容)                  │
│         支持讯飞 Maas、SiliconFlow、OpenAI 等平台            │
└─────────────────────────────────────────────────────────────┘
```

## 环境要求

- Python 3.11+
- Node.js 18+
- LLM API Key（OpenAI 兼容协议）

## 快速开始

### 1. 安装依赖

```bash
# Python 依赖
pip install -r requirements.txt

# 前端依赖
cd frontend && npm install && cd ..
```

### 2. 配置 LLM

复制 `.env.example` 为 `.env`，填入你的 API 配置：

```bash
cp .env.example .env
```

编辑 `.env`：

```env
# LLM API 配置（OpenAI 兼容协议）
LLM_API_KEY=your_api_key_here
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o

# 示例：讯飞 Maas 平台
# LLM_API_KEY=your_model_id
# LLM_BASE_URL=https://maas-coding-api.cn-huabei-1.xf-yun.com/v2
# LLM_MODEL=your_model_id

# 示例：SiliconFlow
# LLM_API_KEY=your_api_key
# LLM_BASE_URL=https://api.siliconflow.cn/v1
# LLM_MODEL=Qwen/Qwen2.5-72B-Instruct
```

### 3. 启动服务

**方式一：开发模式（双终端）**

```bash
# 终端 1：后端
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000

# 终端 2：前端
cd frontend && npm run dev
```

浏览器访问：http://127.0.0.1:5173

**方式二：生产模式（单端口）**

```bash
# 构建前端
cd frontend && npm run build && cd ..

# 启动后端（托管前端静态资源）
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

浏览器访问：http://127.0.0.1:8000

## LLM 模式说明

### AI 模式（默认）

当 `.env` 中配置了有效的 `LLM_API_KEY` 时，系统自动使用 LLM 增强：

| 阶段 | LLM 任务 | 输出 |
|------|----------|------|
| 需求结构化 | 从原始文本提取结构化信息 | inputs, data_ranges, conditions, expected_actions |
| 风险分析 | 评估风险评分和测试优先级 | risk_score(1-10), test_priority(高/中/低), rationale |
| 黑盒用例生成 | 生成具体的测试用例 | 等价类/边界值/决策表用例，含具体 test_data |
| 测试预言 | 合成精确的预期结果 | expected 字段 |
| 审查建议 | 分析测试套件质量 | suggestions, overall_assessment |

### 规则模式（降级）

当出现以下情况时，系统自动降级到规则模式：

1. `.env` 中未配置 `LLM_API_KEY`
2. API Key 无效或过期
3. LLM API 调用失败（网络错误、超时等）

规则模式使用算法和模板实现，确保工具在离线环境下仍可运行：

| 阶段 | 规则实现 |
|------|----------|
| 需求结构化 | 正则匹配关键词提取输入域和约束 |
| 风险分析 | 启发式评分（关键词匹配、条件计数） |
| 黑盒用例生成 | 模板生成（长度边界、锁定阈值、会话超时） |
| 测试预言 | 规则推断（等价类/边界值/决策表逻辑） |

### 手动切换模式

**Web 界面**：在需求输入页面的"AI 模式"下拉框中选择

**命令行**：添加 `--no-llm` 参数
```bash
python -m autotest_design run --input data/sample_requirements.csv --out out --name demo --no-llm
```

### 结果标识

生成的测试套件 JSON 中，`meta.llm_used` 字段标识当前使用的模式：

```json
{
  "name": "demo",
  "meta": {
    "llm_used": true,
    "llm_model": "gpt-4o"
  }
}
```

## 使用指南

### Web 界面

1. **需求输入**：在表格中编辑需求，支持 TXT/CSV/JSON 格式
2. **选择模式**：启用 LLM（AI 增强）或规则模式（离线）
3. **生成分析**：点击"生成分析"按钮，等待流水线完成
4. **查看结果**：
   - **总览**：统计图表（优先级分布、风险分、技术分布）
   - **结构化**：输入域、约束、条件、预期动作
   - **风险**：风险评分、优先级、理由
   - **黑盒**：等价类/边界值/决策表测试用例
   - **白盒**：状态机模型和覆盖序列
   - **审查**：编辑用例、请求 AI 建议、下载报告
5. **导出**：下载 JSON 或 CSV 文件

### API 接口

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | `/api/health` | 健康检查 |
| POST | `/api/pipeline/run` | 运行流水线 |
| POST | `/api/pipeline/upload` | 上传需求文件 |
| GET | `/api/artifacts/download/{name}/{kind}` | 下载结果（json/csv） |
| POST | `/api/review/session` | 创建审查会话 |
| GET | `/api/review/session/{id}` | 获取会话 |
| PUT | `/api/review/session/{id}/case/{case_id}` | 修改用例 |
| POST | `/api/review/session/{id}/case` | 添加用例 |
| DELETE | `/api/review/session/{id}/case/{case_id}` | 删除用例 |
| POST | `/api/review/session/{id}/suggest` | AI 建议 |
| GET | `/api/review/session/{id}/report` | 导出审查报告 |
| GET | `/api/logs` | 查询日志 |
| GET | `/api/logs/stats` | 日志统计 |
| DELETE | `/api/logs` | 清空日志 |

### 命令行

```bash
python -m autotest_design run \
  --input data/sample_requirements.csv \  # 需求文件（CSV/TXT/JSON）
  --out out \                              # 输出目录
  --name demo \                            # 套件名称
  [--no-llm]                               # 禁用 LLM（可选）
```

## 项目结构

```
autotest_design/
├── llm/                    # LLM 客户端
│   ├── client.py           # API 调用
│   ├── config.py           # 配置解析
│   ├── json_parse.py       # JSON 提取
│   └── logger.py           # 日志管理
├── structuring/            # FR 1.1 需求结构化
│   ├── parser.py           # LLM + 正则回退
│   └── llm_parser.py       # LLM 提示词
├── risk/                   # FR 2.0 风险分析
│   ├── analyzer.py         # LLM + 启发式回退
│   └── llm_analyzer.py     # LLM 提示词
├── blackbox/               # FR 3.0 黑盒测试
│   ├── generator.py        # LLM + 模板回退
│   ├── llm_generator.py    # LLM 提示词
│   └── techniques.py       # 技术枚举
├── whitebox/               # FR 4.0 白盒测试
│   └── model.py            # 状态机模型
├── oracle/                 # FR 5.0 测试预言
│   ├── generator.py        # 规则预言 + LLM
│   └── llm_generator.py    # LLM 提示词
├── optimize/               # FR 7.0 套件优化
│   └── suite_optimizer.py  # 风险优先级排序
├── export/                 # FR 6.0 导出
│   ├── json_export.py      # JSON 导出
│   └── csv_export.py       # CSV 导出
├── review/                 # 交互式审查
│   ├── session.py          # 会话管理
│   └── llm_suggest.py      # AI 建议
├── pipeline/               # 流水线编排
│   └── orchestrator.py     # 端到端流程
├── io/                     # 输入输出
│   └── loaders.py          # 文件加载
├── models/                 # 数据模型
│   ├── requirements_model.py
│   ├── risk_model.py
│   └── testcase_model.py
└── cli.py                  # 命令行入口

backend/
└── main.py                 # FastAPI 后端

frontend/
└── src/
    ├── pages/              # 页面组件
    │   ├── InputPage.tsx   # 需求输入
    │   ├── OverviewPage.tsx# 总览仪表盘
    │   ├── StructuredPage.tsx
    │   ├── RiskPage.tsx
    │   ├── BlackboxPage.tsx
    │   ├── WhiteboxPage.tsx
    │   ├── ReviewPage.tsx  # 交互式审查
    │   └── JsonPage.tsx
    └── components/         # 共享组件

docs/prompts/               # 提示词文档
├── FR1.1_structuring.md
├── FR2.0_risk_analysis.md
├── FR3.0_blackbox_generation.md
├── FR5.0_oracle_synthesis.md
└── review_suggestions.md

data/                       # 示例需求
├── sample_requirements.csv
├── sample_requirements.txt
└── sample_requirements.json
```

## 提示词设计

所有 LLM 提示词文档位于 `docs/prompts/`，每个文件包含：

- **System Prompt**：角色定义和任务说明
- **User Prompt 模板**：输入格式和输出要求
- **变量定义**：占位符说明
- **JSON Schema**：输出结构定义
- **示例**：输入/输出样例

| 文件 | 功能 |
|------|------|
| `FR1.1_structuring.md` | 需求结构化提示词 |
| `FR2.0_risk_analysis.md` | 风险分析提示词 |
| `FR3.0_blackbox_generation.md` | 黑盒用例生成提示词 |
| `FR5.0_oracle_synthesis.md` | 测试预言提示词 |
| `review_suggestions.md` | 审查建议提示词 |

## 测试

```bash
python -m pytest tests -v
```

## 目标应用

本工具自带的被测应用位于 `target_app/login_system/`，是一个登录系统模块，包含：

- 用户名/密码认证
- 登录失败锁定机制
- 会话超时管理
- 密码修改功能

## 许可证

MIT License

## 作者

同济大学软件测试课程项目组
