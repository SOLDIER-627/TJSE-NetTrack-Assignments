# LLM V4-Lite 基线记录（覆盖指标扩展）

## 1. 记录元信息

| 项目 | 内容 |
|---|---|
| 记录版本 | `LLM V4-Lite Baseline` |
| 记录日期 | `2026-04-16` |
| 目标模块 | `whitebox_target/order_checkout.py` |
| 测试集 | `tests/test_order_checkout_llm_v3_1.py` |
| 流程定位 | 在 V3.1 基础上新增统计步骤，不改既有生成流程 |
| 统计范围 | 语句、分支、条件（Lite）、路径（Lite）、d-u（Lite） |

---

## 2. 执行命令（可复现）

```powershell
python llm_pipeline_tool.py measure-metrics `
  --module whitebox_target/order_checkout.py `
  --test-target tests/test_order_checkout_llm_v3_1.py `
  --metrics-json-out llm_tool_materials/metrics_order_checkout_v4_lite.json `
  --metrics-md-out llm_tool_materials/metrics_order_checkout_v4_lite.md `
  --timeout-seconds 300
```

---

## 3. 结果摘要

| 指标 | 覆盖率 | 覆盖数 | 总数 |
|---|---:|---:|---:|
| 语句覆盖率 | 92.04% | 104 | 113 |
| 分支覆盖率 | 84.85% | 56 | 66 |
| 条件覆盖率（Lite） | 84.85% | 56 | 66 |
| 路径覆盖率（Basis Path Lite） | 60.42% | 29 | 48 |
| d-u 覆盖率（Lite） | 94.64% | 106 | 112 |

---

## 4. 函数级摘要

| 函数 | 圈复杂度 | 目标路径 | 已观测路径 | 条件结果覆盖 | d-u命中 |
|---|---:|---:|---:|---|---|
| `_round2` | 1 | 1 | 2 | 0/0 | 1/1 |
| `normalize_items` | 18 | 18 | 10 | 24/30 | 34/34 |
| `calculate_subtotal` | 2 | 2 | 3 | 2/2 | 7/9 |
| `calculate_discount` | 12 | 12 | 7 | 13/14 | 21/23 |
| `calculate_shipping` | 13 | 13 | 7 | 17/20 | 18/20 |
| `checkout_order` | 2 | 2 | 5 | 0/0 | 25/25 |

---

## 5. 与 V3.1 的关系

| 维度 | V3.1 | V4-Lite |
|---|---|---|
| 既有主流程（plan/generate/build-tests） | 保持不变 | 保持不变 |
| pytest 执行与通过率 | 43/43 通过 | 复用同一测试集，43/43 通过 |
| 覆盖率口径 | 语句/分支（pytest-cov） | 扩展到 条件/路径/d-u（Lite） |
| 产出形态 | 基线+完整归档 | 同样提供 基线+完整归档 |

---

## 6. 口径说明（Lite）

| 指标 | 口径说明 |
|---|---|
| 条件覆盖率（Lite） | 使用判定点（if/while/for）分支结果命中率近似条件覆盖。 |
| 路径覆盖率（Lite） | 用圈复杂度作为基础路径目标；以单测粒度执行签名估计已观测路径。 |
| d-u覆盖率（Lite） | 使用函数内变量静态候选 def-use 对与动态命中对比值。 |

---

## 7. 产物文件

| 文件 | 用途 |
|---|---|
| `llm_tool_materials/metrics_order_checkout_v4_lite.json` | 结构化统计原始数据 |
| `llm_tool_materials/metrics_order_checkout_v4_lite.md` | 统计结果可读摘要 |
| `llm_tool_materials/metrics_order_checkout_v4_lite.log` | 子命令执行日志 |
| `llm_tool_materials/LLM_V4_Lite_完整归档.md` | V4-Lite 全量归档 |

