# Login/Auth 三组同口径对比（V4-Lite）

目标模块：`login_system/auth.py`  
统计口径：`statement / branch / condition-lite / path-lite / d-u-lite`  
对比对象：
- AI 原始：`tests/test_login.py`
- AI + 人工修订：`tests/test_login_ai_revised.py`
- 传统手工 baseline：`tests/test_login_auth_manual_baseline.py`

| 方案 | 测试通过情况 | 通过率 | 语句覆盖率 | 分支覆盖率 | 条件覆盖率（Lite） | 路径覆盖率（Lite） | d-u覆盖率（Lite） |
|---|---:|---:|---:|---:|---:|---:|---:|
| AI（原始） | 35 / 38 | 92.1% | 75.86% | 61.54% | 61.54% | 61.9% | 78.79% |
| AI + 人工修订 | 38 / 38 | 100.0% | 100.0% | 100.0% | 100.0% | 95.24% | 78.79% |
| 手工 baseline | 18 / 18 | 100.0% | 100.0% | 100.0% | 100.0% | 80.95% | 100.0% |

## 解读

1. AI 原始版主要损失在 oracle 偏差，导致 3 条失败，并连带压低覆盖表现。
2. AI + 人工修订版在不改被测代码前提下修正预期，恢复到 100% 通过，且结构覆盖显著提升。
3. 手工 baseline 在 d-u 覆盖上更强，体现了人工针对定义-使用链路定向补样的优势。

## 数据来源

- `llm_tool_materials/metrics_login_ai_raw_v4_lite.json`
- `llm_tool_materials/metrics_login_ai_revised_v4_lite.json`
- `llm_tool_materials/metrics_login_manual_v4_lite.json`
