# LLM V4-Lite 完整归档（覆盖指标扩展）

## 1. 归档元信息

| 项目 | 内容 |
|---|---|
| 归档版本 | `LLM_V4_Lite_完整归档` |
| 归档日期 | `2026-04-16` |
| 对应基线 | `LLM_V4_Lite_基线记录.md` |
| 目标模块 | `whitebox_target/order_checkout.py` |
| 范围说明 | 在既有流程上新增 `measure-metrics` 统计步骤 |

---

## 2. 归档文件清单

| 类型 | 文件路径 |
|---|---|
| V4-Lite 基线记录 | `llm_tool_materials/LLM_V4_Lite_基线记录.md` |
| 指标JSON原始输出 | `llm_tool_materials/metrics_order_checkout_v4_lite.json` |
| 指标Markdown摘要 | `llm_tool_materials/metrics_order_checkout_v4_lite.md` |
| 指标命令执行日志 | `llm_tool_materials/metrics_order_checkout_v4_lite.log` |

---

## 3. 基线记录（完整）

````markdown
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


````

---

## 4. 指标JSON（完整）

```json
{
  "meta": {
    "generated_at": "2026-04-16T16:51:12",
    "project_root": "E:\\Homework\\SoftwareTest\\Assignment1\\soft-test-assignment1",
    "module_path": "E:\\Homework\\SoftwareTest\\Assignment1\\soft-test-assignment1\\whitebox_target\\order_checkout.py",
    "module_import": "whitebox_target.order_checkout",
    "test_targets": [
      "tests/test_order_checkout_llm_v3_1.py"
    ],
    "coverage_entry_key": "whitebox_target\\order_checkout.py",
    "pytest_return_code": 0,
    "pytest_du_trace_return_code": 0
  },
  "statement": {
    "covered": 104,
    "total": 113,
    "coverage_percent": 92.04,
    "missing_lines": [
      42,
      63,
      68,
      81,
      83,
      108,
      148,
      150,
      152
    ]
  },
  "branch": {
    "covered": 56,
    "total": 66,
    "coverage_percent": 84.85,
    "missing_branches": [
      [
        41,
        42
      ],
      [
        62,
        63
      ],
      [
        67,
        68
      ],
      [
        80,
        81
      ],
      [
        82,
        83
      ],
      [
        85,
        40
      ],
      [
        107,
        108
      ],
      [
        147,
        148
      ],
      [
        149,
        150
      ],
      [
        151,
        152
      ]
    ],
    "partial_branches": 10
  },
  "condition_lite": {
    "covered_outcomes": 56,
    "total_outcomes": 66,
    "coverage_percent": 84.85
  },
  "path_lite": {
    "observed_paths": 29,
    "target_paths": 48,
    "coverage_percent": 60.42,
    "path_max_tests": 80
  },
  "du_lite": {
    "covered_pairs": 106,
    "total_pairs": 112,
    "coverage_percent": 94.64
  },
  "functions": [
    {
      "name": "_round2",
      "line_range": {
        "start": 29,
        "end": 31
      },
      "cyclomatic_complexity": 1,
      "condition_points": [],
      "condition": {
        "covered_outcomes": 0,
        "total_outcomes": 0,
        "coverage_percent": 0.0
      },
      "path": {
        "target_paths": 1,
        "observed_paths": 2,
        "coverage_percent": 100.0
      },
      "du": {
        "covered_pairs": 1,
        "total_pairs": 1,
        "coverage_percent": 100.0
      }
    },
    {
      "name": "calculate_discount",
      "line_range": {
        "start": 101,
        "end": 137
      },
      "cyclomatic_complexity": 12,
      "condition_points": [
        {
          "line": 107,
          "kind": "if",
          "expr": "subtotal < 0"
        },
        {
          "line": 111,
          "kind": "if",
          "expr": "member not in MEMBERSHIP_DISCOUNT"
        },
        {
          "line": 118,
          "kind": "if",
          "expr": "coupon_code == \"SAVE10\""
        },
        {
          "line": 120,
          "kind": "if",
          "expr": "coupon_code == \"NEWUSER15\""
        },
        {
          "line": 122,
          "kind": "if",
          "expr": "coupon_code == \"HALF20\""
        },
        {
          "line": 124,
          "kind": "if",
          "expr": "coupon_code in (\"\", \"NO_DISCOUNT\", \"FREESHIP\")"
        },
        {
          "line": 129,
          "kind": "if",
          "expr": "coupon_code == \"NEWUSER15\""
        }
      ],
      "condition": {
        "covered_outcomes": 13,
        "total_outcomes": 14,
        "coverage_percent": 92.86
      },
      "path": {
        "target_paths": 12,
        "observed_paths": 7,
        "coverage_percent": 58.33
      },
      "du": {
        "covered_pairs": 21,
        "total_pairs": 23,
        "coverage_percent": 91.3
      }
    },
    {
      "name": "calculate_shipping",
      "line_range": {
        "start": 140,
        "end": 174
      },
      "cyclomatic_complexity": 13,
      "condition_points": [
        {
          "line": 147,
          "kind": "if",
          "expr": "payable_amount < 0"
        },
        {
          "line": 149,
          "kind": "if",
          "expr": "total_weight < 0"
        },
        {
          "line": 151,
          "kind": "if",
          "expr": "not isinstance(region, str)"
        },
        {
          "line": 155,
          "kind": "if",
          "expr": "region_key not in SHIPPING_BASE"
        },
        {
          "line": 159,
          "kind": "if",
          "expr": "express"
        },
        {
          "line": 161,
          "kind": "if",
          "expr": "total_weight > 5"
        },
        {
          "line": 166,
          "kind": "if",
          "expr": "not express"
        },
        {
          "line": 167,
          "kind": "if",
          "expr": "payable_amount >= 88 and region_key != \"remote\""
        },
        {
          "line": 169,
          "kind": "if",
          "expr": "coupon_code == \"FREESHIP\" and payable_amount >= 50"
        },
        {
          "line": 172,
          "kind": "if",
          "expr": "free_shipping"
        }
      ],
      "condition": {
        "covered_outcomes": 17,
        "total_outcomes": 20,
        "coverage_percent": 85.0
      },
      "path": {
        "target_paths": 13,
        "observed_paths": 7,
        "coverage_percent": 53.85
      },
      "du": {
        "covered_pairs": 18,
        "total_pairs": 20,
        "coverage_percent": 90.0
      }
    },
    {
      "name": "calculate_subtotal",
      "line_range": {
        "start": 91,
        "end": 98
      },
      "cyclomatic_complexity": 2,
      "condition_points": [
        {
          "line": 95,
          "kind": "for",
          "expr": "<iter>"
        }
      ],
      "condition": {
        "covered_outcomes": 2,
        "total_outcomes": 2,
        "coverage_percent": 100.0
      },
      "path": {
        "target_paths": 2,
        "observed_paths": 3,
        "coverage_percent": 100.0
      },
      "du": {
        "covered_pairs": 7,
        "total_pairs": 9,
        "coverage_percent": 77.78
      }
    },
    {
      "name": "checkout_order",
      "line_range": {
        "start": 177,
        "end": 214
      },
      "cyclomatic_complexity": 2,
      "condition_points": [],
      "condition": {
        "covered_outcomes": 0,
        "total_outcomes": 0,
        "coverage_percent": 0.0
      },
      "path": {
        "target_paths": 2,
        "observed_paths": 5,
        "coverage_percent": 100.0
      },
      "du": {
        "covered_pairs": 25,
        "total_pairs": 25,
        "coverage_percent": 100.0
      }
    },
    {
      "name": "normalize_items",
      "line_range": {
        "start": 34,
        "end": 88
      },
      "cyclomatic_complexity": 18,
      "condition_points": [
        {
          "line": 35,
          "kind": "if",
          "expr": "not isinstance(items, list) or not items"
        },
        {
          "line": 40,
          "kind": "for",
          "expr": "<iter>"
        },
        {
          "line": 41,
          "kind": "if",
          "expr": "not isinstance(item, dict)"
        },
        {
          "line": 49,
          "kind": "if",
          "expr": "not isinstance(sku_raw, str)"
        },
        {
          "line": 52,
          "kind": "if",
          "expr": "not sku"
        },
        {
          "line": 55,
          "kind": "if",
          "expr": "not isinstance(qty, int)"
        },
        {
          "line": 57,
          "kind": "if",
          "expr": "qty <= 0 or qty > MAX_QTY_PER_LINE"
        },
        {
          "line": 60,
          "kind": "if",
          "expr": "not isinstance(unit_price, (int, float))"
        },
        {
          "line": 62,
          "kind": "if",
          "expr": "unit_price < 0"
        },
        {
          "line": 65,
          "kind": "if",
          "expr": "not isinstance(unit_weight, (int, float))"
        },
        {
          "line": 67,
          "kind": "if",
          "expr": "unit_weight < 0"
        },
        {
          "line": 70,
          "kind": "if",
          "expr": "sku not in merged"
        },
        {
          "line": 80,
          "kind": "if",
          "expr": "existing[\"unit_price\"] != float(unit_price)"
        },
        {
          "line": 82,
          "kind": "if",
          "expr": "existing[\"unit_weight\"] != float(unit_weight)"
        },
        {
          "line": 85,
          "kind": "if",
          "expr": "existing[\"qty\"] > MAX_QTY_PER_LINE"
        }
      ],
      "condition": {
        "covered_outcomes": 24,
        "total_outcomes": 30,
        "coverage_percent": 80.0
      },
      "path": {
        "target_paths": 18,
        "observed_paths": 10,
        "coverage_percent": 55.56
      },
      "du": {
        "covered_pairs": 34,
        "total_pairs": 34,
        "coverage_percent": 100.0
      }
    }
  ],
  "raw_pytest_output": {
    "coverage_stdout": "============================= test session starts =============================\nplatform win32 -- Python 3.12.7, pytest-7.4.0, pluggy-1.0.0 -- D:\\machineLearning\\anaconda3\\python.exe\ncachedir: .pytest_cache\nrootdir: E:\\Homework\\SoftwareTest\\Assignment1\\soft-test-assignment1\nplugins: cov-4.1.0\ncollecting ... collected 43 items\n\ntests/test_order_checkout_llm_v3_1.py::TestNormalizeItemsGenerated::test_tc_001 PASSED [  2%]\ntests/test_order_checkout_llm_v3_1.py::TestNormalizeItemsGenerated::test_tc_002 PASSED [  4%]\ntests/test_order_checkout_llm_v3_1.py::TestNormalizeItemsGenerated::test_tc_003 PASSED [  6%]\ntests/test_order_checkout_llm_v3_1.py::TestNormalizeItemsGenerated::test_tc_004 PASSED [  9%]\ntests/test_order_checkout_llm_v3_1.py::TestNormalizeItemsGenerated::test_tc_005 PASSED [ 11%]\ntests/test_order_checkout_llm_v3_1.py::TestNormalizeItemsGenerated::test_tc_006 PASSED [ 13%]\ntests/test_order_checkout_llm_v3_1.py::TestNormalizeItemsGenerated::test_tc_007 PASSED [ 16%]\ntests/test_order_checkout_llm_v3_1.py::TestNormalizeItemsGenerated::test_tc_008 PASSED [ 18%]\ntests/test_order_checkout_llm_v3_1.py::TestNormalizeItemsGenerated::test_tc_009 PASSED [ 20%]\ntests/test_order_checkout_llm_v3_1.py::TestNormalizeItemsGenerated::test_tc_010 PASSED [ 23%]\ntests/test_order_checkout_llm_v3_1.py::TestCalculateSubtotalGenerated::test_tc_011 PASSED [ 25%]\ntests/test_order_checkout_llm_v3_1.py::TestCalculateSubtotalGenerated::test_tc_012 PASSED [ 27%]\ntests/test_order_checkout_llm_v3_1.py::TestCalculateSubtotalGenerated::test_tc_013 PASSED [ 30%]\ntests/test_order_checkout_llm_v3_1.py::TestCalculateSubtotalGenerated::test_tc_014 PASSED [ 32%]\ntests/test_order_checkout_llm_v3_1.py::TestCalculateSubtotalGenerated::test_tc_015 PASSED [ 34%]\ntests/test_order_checkout_llm_v3_1.py::TestCalculateDiscountGenerated::test_tc_016 PASSED [ 37%]\ntests/test_order_checkout_llm_v3_1.py::TestCalculateDiscountGenerated::test_tc_017 PASSED [ 39%]\ntests/test_order_checkout_llm_v3_1.py::TestCalculateDiscountGenerated::test_tc_018 PASSED [ 41%]\ntests/test_order_checkout_llm_v3_1.py::TestCalculateDiscountGenerated::test_tc_019 PASSED [ 44%]\ntests/test_order_checkout_llm_v3_1.py::TestCalculateDiscountGenerated::test_tc_020 PASSED [ 46%]\ntests/test_order_checkout_llm_v3_1.py::TestCalculateDiscountGenerated::test_tc_021 PASSED [ 48%]\ntests/test_order_checkout_llm_v3_1.py::TestCalculateDiscountGenerated::test_tc_022 PASSED [ 51%]\ntests/test_order_checkout_llm_v3_1.py::TestCalculateDiscountGenerated::test_tc_023 PASSED [ 53%]\ntests/test_order_checkout_llm_v3_1.py::TestCalculateDiscountGenerated::test_tc_024 PASSED [ 55%]\ntests/test_order_checkout_llm_v3_1.py::TestCalculateShippingGenerated::test_tc_025 PASSED [ 58%]\ntests/test_order_checkout_llm_v3_1.py::TestCalculateShippingGenerated::test_tc_026 PASSED [ 60%]\ntests/test_order_checkout_llm_v3_1.py::TestCalculateShippingGenerated::test_tc_027 PASSED [ 62%]\ntests/test_order_checkout_llm_v3_1.py::TestCalculateShippingGenerated::test_tc_028 PASSED [ 65%]\ntests/test_order_checkout_llm_v3_1.py::TestCalculateShippingGenerated::test_tc_029 PASSED [ 67%]\ntests/test_order_checkout_llm_v3_1.py::TestCalculateShippingGenerated::test_tc_030 PASSED [ 69%]\ntests/test_order_checkout_llm_v3_1.py::TestCalculateShippingGenerated::test_tc_031 PASSED [ 72%]\ntests/test_order_checkout_llm_v3_1.py::TestCalculateShippingGenerated::test_tc_032 PASSED [ 74%]\ntests/test_order_checkout_llm_v3_1.py::TestCalculateShippingGenerated::test_tc_033 PASSED [ 76%]\ntests/test_order_checkout_llm_v3_1.py::TestCheckoutOrderGenerated::test_tc_034 PASSED [ 79%]\ntests/test_order_checkout_llm_v3_1.py::TestCheckoutOrderGenerated::test_tc_035 PASSED [ 81%]\ntests/test_order_checkout_llm_v3_1.py::TestCheckoutOrderGenerated::test_tc_036 PASSED [ 83%]\ntests/test_order_checkout_llm_v3_1.py::TestCheckoutOrderGenerated::test_tc_037 PASSED [ 86%]\ntests/test_order_checkout_llm_v3_1.py::TestCheckoutOrderGenerated::test_tc_038 PASSED [ 88%]\ntests/test_order_checkout_llm_v3_1.py::TestCheckoutOrderGenerated::test_tc_039 PASSED [ 90%]\ntests/test_order_checkout_llm_v3_1.py::TestCheckoutOrderGenerated::test_tc_040 PASSED [ 93%]\ntests/test_order_checkout_llm_v3_1.py::TestCheckoutOrderGenerated::test_tc_041 PASSED [ 95%]\ntests/test_order_checkout_llm_v3_1.py::TestCheckoutOrderGenerated::test_tc_042 PASSED [ 97%]\ntests/test_order_checkout_llm_v3_1.py::TestCheckoutOrderGenerated::test_tc_043 PASSED [100%]\n\n---------- coverage: platform win32, python 3.12.7-final-0 -----------\nName                                Stmts   Miss Branch BrPart  Cover   Missing\n-------------------------------------------------------------------------------\nwhitebox_target\\order_checkout.py     113      9     66     10    89%   42, 63, 68, 81, 83, 85->40, 108, 148, 150, 152\n-------------------------------------------------------------------------------\nTOTAL                                 113      9     66     10    89%\nCoverage JSON written to file E:/Homework/SoftwareTest/Assignment1/soft-test-assignment1/llm_tool_materials/.llm_metrics_tmp/coverage_metrics_main.json\n\n\n============================= 43 passed in 0.22s ==============================\n",
    "coverage_stderr": ""
  }
}

```

---

## 5. 指标Markdown（完整）

````markdown
# V4-Lite 白盒指标统计

## 1. 元信息

| 项目 | 内容 |
|---|---|
| 生成时间 | `2026-04-16T16:51:12` |
| 目标模块 | `E:\Homework\SoftwareTest\Assignment1\soft-test-assignment1\whitebox_target\order_checkout.py` |
| 模块导入路径 | `whitebox_target.order_checkout` |
| 测试目标 | `tests/test_order_checkout_llm_v3_1.py` |
| 统计口径 | `V4-Lite（条件/路径/d-u 为工程化近似口径）` |

---

## 2. 总体指标

| 指标 | 覆盖率 | 覆盖数 | 总数 |
|---|---:|---:|---:|
| 语句覆盖率 | 92.04% | 104 | 113 |
| 分支覆盖率 | 84.85% | 56 | 66 |
| 条件覆盖率（Lite） | 84.85% | 56 | 66 |
| 路径覆盖率（Basis Path Lite） | 60.42% | 29 | 48 |
| d-u覆盖率（Lite） | 94.64% | 106 | 112 |

---

## 3. 函数级明细

| 函数 | 圈复杂度 | 目标路径 | 已观测路径 | 条件结果覆盖 | d-u命中 |
|---|---:|---:|---:|---|---|
| `_round2` | 1 | 1 | 2 | 0/0 | 1/1 |
| `calculate_discount` | 12 | 12 | 7 | 13/14 | 21/23 |
| `calculate_shipping` | 13 | 13 | 7 | 17/20 | 18/20 |
| `calculate_subtotal` | 2 | 2 | 3 | 2/2 | 7/9 |
| `checkout_order` | 2 | 2 | 5 | 0/0 | 25/25 |
| `normalize_items` | 18 | 18 | 10 | 24/30 | 34/34 |

---

## 4. 口径说明（V4-Lite）

| 指标 | 口径说明 |
|---|---|
| 条件覆盖率（Lite） | 使用判定点（if/while/for）的分支结果命中率近似条件覆盖。 |
| 路径覆盖率（Lite） | 使用圈复杂度作为基础路径目标；以“单测粒度的执行签名”估计已观测路径。 |
| d-u覆盖率（Lite） | 基于函数内变量定义/使用的静态候选对与动态命中对做比例统计。 |

````

---

## 6. 执行日志（完整）

```text
...........................................                              [100%]
43 passed in 0.55s
[OK] V4-Lite metrics JSON: E:\Homework\SoftwareTest\Assignment1\soft-test-assignment1\llm_tool_materials\metrics_order_checkout_v4_lite.json
[OK] V4-Lite metrics markdown: E:\Homework\SoftwareTest\Assignment1\soft-test-assignment1\llm_tool_materials\metrics_order_checkout_v4_lite.md
[INFO] Coverage summary: stmt=92.04%, branch=84.85%, cond-lite=84.85%, path-lite=60.42%, du-lite=94.64%

```

---

## 7. 归档说明

| 项目 | 说明 |
|---|---|
| 归档策略 | 原样收录 V4-Lite 关键产物，不改写原始输出 |
| 提交建议 | 与 `LLM_V3_完整归档.md`、`LLM_V3_1_完整归档.md` 配套提交，体现版本演进 |
| 后续扩展 | 如升级到 V4.1（非Lite口径），建议另建独立归档文件 |
