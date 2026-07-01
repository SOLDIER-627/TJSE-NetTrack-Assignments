# 模块分工建议（可改）

| 目录 / 模块 | 对应作业 FR | 说明 |
|-------------|-------------|------|
| `autotest_design/io/` | FR 1.0 | CSV / 文本 / 交互输入导入 |
| `autotest_design/structuring/` | FR 1.1 | 需求分块、字段/条件/预期动作标注 |
| `autotest_design/risk/` | FR 2.0 | 风险分、测试优先级（高/中/低） |
| `autotest_design/blackbox/` | FR 3.0 | 等价类、边界值、决策表等 ≥3 种技术 |
| `autotest_design/whitebox/` | FR 4.0（加分） | 状态/覆盖模型；可对接 `_vendor_copies/llm_pipeline_tool.py` |
| `autotest_design/oracle/` | FR 5.0（加分） | 预期结果 / 预言生成 |
| `autotest_design/export/` | FR 6.0 | JSON / CSV /（可选）Excel |
| `autotest_design/optimize/` | FR 7.0（加分） | 套件排序或最小化 |
| `autotest_design/review/` | 作业「主要内容」 | 交互式审查、修订覆盖项与用例 |
| `autotest_design/pipeline/` | — | 串联各阶段、工件路径与版本 |
| `backend/` | — | FastAPI：API 契约、CORS、文件下载；与流水线对接 |
| `frontend/` | — | React 界面：需求编辑、触发生成、结果展示（演示视频） |
| `target_app/` | — | **被测应用**（仅 `login_system`），文档与测试计划针对此目录 |

团队可在本文件更新姓名与负责边界。
