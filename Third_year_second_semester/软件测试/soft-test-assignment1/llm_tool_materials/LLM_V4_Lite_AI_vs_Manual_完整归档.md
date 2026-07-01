# LLM V4-Lite AI vs Manual 完整归档

## 1. 归档元信息

| 项目 | 内容 |
|---|---|
| 归档版本 | `LLM_V4_Lite_AI_vs_Manual_完整归档` |
| 归档日期 | `2026-04-16` |
| 模块 | `whitebox_target/order_checkout.py` |
| 对比对象A | `AI_V4_Lite`（双LLM + V3.1用例 + measure-metrics） |
| 对比对象B | `Manual_Baseline`（传统手工白盒用例 + measure-metrics） |
| 对比口径 | 语句、分支、条件（Lite）、路径（Lite）、d-u（Lite） |

---

## 2. 归档文件清单

| 类型 | 文件 |
|---|---|
| 手工基线测试 | `tests/test_order_checkout_manual_baseline.py` |
| AI 指标 JSON | `llm_tool_materials/metrics_order_checkout_v4_lite.json` |
| AI 指标 MD | `llm_tool_materials/metrics_order_checkout_v4_lite.md` |
| AI 指标日志 | `llm_tool_materials/metrics_order_checkout_v4_lite.log` |
| 手工指标 JSON | `llm_tool_materials/metrics_order_checkout_manual_v4_lite.json` |
| 手工指标 MD | `llm_tool_materials/metrics_order_checkout_manual_v4_lite.md` |
| 手工指标日志 | `llm_tool_materials/metrics_order_checkout_manual_v4_lite.log` |
| AI vs 手工对比 MD | `llm_tool_materials/metrics_compare_ai_vs_manual_v4_lite.md` |
| AI vs 手工对比 JSON | `llm_tool_materials/metrics_compare_ai_vs_manual_v4_lite.json` |

---

## 3. 可复现命令（原样）

```powershell
# 1) 运行传统手工 baseline 测试 + pytest-cov
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
python -m pytest -p pytest_cov tests/test_order_checkout_manual_baseline.py -v --cov=whitebox_target.order_checkout --cov-branch --cov-report=term-missing

# 2) 统计手工 baseline 的 V4-Lite 五指标
python llm_pipeline_tool.py measure-metrics `
  --module whitebox_target/order_checkout.py `
  --test-target tests/test_order_checkout_manual_baseline.py `
  --metrics-json-out llm_tool_materials/metrics_order_checkout_manual_v4_lite.json `
  --metrics-md-out llm_tool_materials/metrics_order_checkout_manual_v4_lite.md `
  --timeout-seconds 300

# 3) AI 与手工自动对比
python llm_pipeline_tool.py compare-metrics `
  --left-json llm_tool_materials/metrics_order_checkout_v4_lite.json `
  --left-name AI_V4_Lite `
  --right-json llm_tool_materials/metrics_order_checkout_manual_v4_lite.json `
  --right-name Manual_Baseline `
  --out-md llm_tool_materials/metrics_compare_ai_vs_manual_v4_lite.md `
  --out-json llm_tool_materials/metrics_compare_ai_vs_manual_v4_lite.json
```

---

## 4. 手工白盒 Baseline 测试文件（完整）

```python
"""Traditional manual white-box baseline tests for order_checkout."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from whitebox_target.order_checkout import (
    _round2,
    calculate_discount,
    calculate_shipping,
    calculate_subtotal,
    checkout_order,
    normalize_items,
)


def test_round2_handles_floating_artifact():
    assert _round2(9.9999999) == 10.0


def test_normalize_items_merge_same_sku_within_limit():
    items = [
        {"sku": "a1", "qty": 1, "unit_price": 10},
        {"sku": "A1", "qty": 2, "unit_price": 10},
    ]
    assert normalize_items(items) == [{"sku": "A1", "qty": 3, "unit_price": 10.0, "unit_weight": 0.0}]


def test_normalize_items_non_list_raises_valueerror():
    with pytest.raises(ValueError):
        normalize_items("bad")  # type: ignore[arg-type]


def test_normalize_items_empty_list_raises_valueerror():
    with pytest.raises(ValueError):
        normalize_items([])


def test_normalize_items_non_dict_item_raises_typeerror():
    with pytest.raises(TypeError):
        normalize_items([1])  # type: ignore[list-item]


def test_normalize_items_sku_not_string_raises_typeerror():
    with pytest.raises(TypeError):
        normalize_items([{"sku": 123, "qty": 1, "unit_price": 10}])


def test_normalize_items_sku_empty_after_strip_raises_valueerror():
    with pytest.raises(ValueError):
        normalize_items([{"sku": "   ", "qty": 1, "unit_price": 10}])


def test_normalize_items_qty_not_int_raises_typeerror():
    with pytest.raises(TypeError):
        normalize_items([{"sku": "A1", "qty": "1", "unit_price": 10}])  # type: ignore[dict-item]


def test_normalize_items_qty_out_of_range_raises_valueerror():
    with pytest.raises(ValueError):
        normalize_items([{"sku": "A1", "qty": 100, "unit_price": 10}])


def test_normalize_items_unit_price_not_numeric_raises_typeerror():
    with pytest.raises(TypeError):
        normalize_items([{"sku": "A1", "qty": 1, "unit_price": "10"}])  # type: ignore[dict-item]


def test_normalize_items_unit_price_negative_raises_valueerror():
    with pytest.raises(ValueError):
        normalize_items([{"sku": "A1", "qty": 1, "unit_price": -1}])


def test_normalize_items_unit_weight_not_numeric_raises_typeerror():
    with pytest.raises(TypeError):
        normalize_items([{"sku": "A1", "qty": 1, "unit_price": 10, "unit_weight": "x"}])  # type: ignore[dict-item]


def test_normalize_items_unit_weight_negative_raises_valueerror():
    with pytest.raises(ValueError):
        normalize_items([{"sku": "A1", "qty": 1, "unit_price": 10, "unit_weight": -0.1}])


def test_normalize_items_duplicate_price_mismatch_raises_valueerror():
    with pytest.raises(ValueError):
        normalize_items(
            [
                {"sku": "A1", "qty": 1, "unit_price": 10, "unit_weight": 1.0},
                {"sku": "A1", "qty": 1, "unit_price": 11, "unit_weight": 1.0},
            ]
        )


def test_normalize_items_duplicate_weight_mismatch_raises_valueerror():
    with pytest.raises(ValueError):
        normalize_items(
            [
                {"sku": "A1", "qty": 1, "unit_price": 10, "unit_weight": 1.0},
                {"sku": "A1", "qty": 1, "unit_price": 10, "unit_weight": 2.0},
            ]
        )


def test_normalize_items_merged_qty_exceeds_limit_raises_valueerror():
    with pytest.raises(ValueError):
        normalize_items(
            [
                {"sku": "A1", "qty": 99, "unit_price": 10, "unit_weight": 1.0},
                {"sku": "A1", "qty": 1, "unit_price": 10, "unit_weight": 1.0},
            ]
        )


def test_calculate_subtotal_happy_path():
    subtotal, total_weight, lines = calculate_subtotal([{"sku": "B1", "qty": 2, "unit_price": 3, "unit_weight": 1.5}])
    assert (subtotal, total_weight, lines) == (
        6.0,
        3.0,
        [{"sku": "B1", "qty": 2, "unit_price": 3.0, "unit_weight": 1.5}],
    )


def test_calculate_subtotal_propagates_items_error():
    with pytest.raises(ValueError):
        calculate_subtotal([])


def test_calculate_discount_negative_subtotal_raises_valueerror():
    with pytest.raises(ValueError):
        calculate_discount(-1)


def test_calculate_discount_invalid_membership_raises_valueerror():
    with pytest.raises(ValueError):
        calculate_discount(100, membership="diamond")


def test_calculate_discount_save10_threshold():
    assert calculate_discount(99, membership="none", coupon="SAVE10") == (0.0, "stackable")
    assert calculate_discount(100, membership="none", coupon="SAVE10") == (10.0, "stackable")


def test_calculate_discount_newuser15_strategy_is_better_of():
    assert calculate_discount(80, membership="silver", coupon="NEWUSER15", first_order=False) == (
        4.0,
        "better_of_membership_or_newuser",
    )
    assert calculate_discount(80, membership="none", coupon="NEWUSER15", first_order=True) == (
        12.0,
        "better_of_membership_or_newuser",
    )


def test_calculate_discount_half20_branches():
    assert calculate_discount(199, membership="none", coupon="HALF20") == (0.0, "stackable")
    assert calculate_discount(200, membership="none", coupon="HALF20") == (20.0, "stackable")


def test_calculate_discount_unknown_coupon_raises_valueerror():
    with pytest.raises(ValueError):
        calculate_discount(100, membership="none", coupon="WHATEVER")


def test_calculate_discount_freeship_keeps_coupon_discount_zero():
    assert calculate_discount(100, membership="gold", coupon="FREESHIP") == (10.0, "stackable")


def test_calculate_shipping_negative_payable_raises_valueerror():
    with pytest.raises(ValueError):
        calculate_shipping(-0.1, 1.0, "local")


def test_calculate_shipping_negative_weight_raises_valueerror():
    with pytest.raises(ValueError):
        calculate_shipping(10.0, -1.0, "local")


def test_calculate_shipping_region_not_string_raises_typeerror():
    with pytest.raises(TypeError):
        calculate_shipping(10.0, 1.0, 1)  # type: ignore[arg-type]


def test_calculate_shipping_invalid_region_raises_valueerror():
    with pytest.raises(ValueError):
        calculate_shipping(10.0, 1.0, "moon")


def test_calculate_shipping_threshold_free_shipping_local():
    assert calculate_shipping(88.0, 1.0, "local", express=False) == (0.0, True)


def test_calculate_shipping_remote_not_eligible_for_threshold_free_shipping():
    assert calculate_shipping(88.0, 1.0, "remote", express=False) == (20.0, False)


def test_calculate_shipping_freeship_coupon_behavior():
    assert calculate_shipping(50.0, 1.0, "domestic", express=False, coupon="FREESHIP") == (0.0, True)
    assert calculate_shipping(50.0, 1.0, "domestic", express=True, coupon="FREESHIP") == (22.0, False)


def test_calculate_shipping_overweight_and_boundary():
    assert calculate_shipping(40.0, 6.2, "domestic", express=True) == (26.0, False)
    assert calculate_shipping(10.0, 5.0, "local", express=False) == (8.0, False)


def test_checkout_order_happy_path():
    result = checkout_order(
        items=[{"sku": "SKU1", "qty": 1, "unit_price": 50}],
        region="domestic",
        membership="silver",
        coupon="SAVE10",
    )
    assert result["subtotal"] == 50.0
    assert result["discount"] == 2.5
    assert result["payable"] == 47.5
    assert result["shipping"] == 12.0
    assert result["risk_tag"] == "NORMAL"


def test_checkout_order_invalid_items_propagates_valueerror():
    with pytest.raises(ValueError):
        checkout_order(items="bad", region="local")  # type: ignore[arg-type]


def test_checkout_order_invalid_region_propagates_valueerror():
    with pytest.raises(ValueError):
        checkout_order(items=[{"sku": "A1", "qty": 1, "unit_price": 10}], region="invalid")


def test_checkout_order_high_value_risk_tag():
    result = checkout_order(
        items=[{"sku": "A1", "qty": 10, "unit_price": 50, "unit_weight": 0.1}],
        region="remote",
        membership="none",
        coupon="NO_DISCOUNT",
    )
    assert result["total"] == 520.0
    assert result["risk_tag"] == "HIGH_VALUE"


def test_checkout_order_freeship_coupon_integration():
    result = checkout_order(
        items=[{"sku": "A1", "qty": 2, "unit_price": 30, "unit_weight": 1.0}],
        region="domestic",
        membership="none",
        coupon="FREESHIP",
        express=False,
    )
    assert result["payable"] == 60.0
    assert result["shipping"] == 0.0
    assert result["free_shipping"] is True
```

---

## 5. 手工 baseline pytest-cov 结果（原始摘要）

```text
============================= test session starts =============================
platform win32 -- Python 3.12.7, pytest-7.4.0, pluggy-1.0.0 -- D:\machineLearning\anaconda3\python.exe
cachedir: .pytest_cache
rootdir: E:\Homework\SoftwareTest\Assignment1\soft-test-assignment1
plugins: cov-4.1.0
collecting ... collected 38 items
...
---------- coverage: platform win32, python 3.12.7-final-0 -----------
Name                                Stmts   Miss Branch BrPart  Cover   Missing
-------------------------------------------------------------------------------
whitebox_target\order_checkout.py     113      0     66      0   100%
-------------------------------------------------------------------------------
TOTAL                                 113      0     66      0   100%
============================= 38 passed in 0.25s ==============================
```

---

## 6. 手工方案 V4-Lite 指标（完整可读版）

````markdown
# V4-Lite 白盒指标统计

## 1. 元信息

| 项目 | 内容 |
|---|---|
| 生成时间 | `2026-04-16T17:15:40` |
| 目标模块 | `E:\Homework\SoftwareTest\Assignment1\soft-test-assignment1\whitebox_target\order_checkout.py` |
| 模块导入路径 | `whitebox_target.order_checkout` |
| 测试目标 | `tests/test_order_checkout_manual_baseline.py` |
| 统计口径 | `V4-Lite（条件/路径/d-u 为工程化近似口径）` |

---

## 2. 总体指标

| 指标 | 覆盖率 | 覆盖数 | 总数 |
|---|---:|---:|---:|
| 语句覆盖率 | 100.0% | 113 | 113 |
| 分支覆盖率 | 100.0% | 66 | 66 |
| 条件覆盖率（Lite） | 100.0% | 66 | 66 |
| 路径覆盖率（Basis Path Lite） | 81.25% | 39 | 48 |
| d-u覆盖率（Lite） | 94.64% | 106 | 112 |

---

## 3. 函数级明细

| 函数 | 圈复杂度 | 目标路径 | 已观测路径 | 条件结果覆盖 | d-u命中 |
|---|---:|---:|---:|---|---|
| `_round2` | 1 | 1 | 2 | 0/0 | 1/1 |
| `calculate_discount` | 12 | 12 | 8 | 14/14 | 21/23 |
| `calculate_shipping` | 13 | 13 | 10 | 20/20 | 18/20 |
| `calculate_subtotal` | 2 | 2 | 3 | 2/2 | 7/9 |
| `checkout_order` | 2 | 2 | 4 | 0/0 | 25/25 |
| `normalize_items` | 18 | 18 | 16 | 30/30 | 34/34 |

---

## 4. 口径说明（V4-Lite）

| 指标 | 口径说明 |
|---|---|
| 条件覆盖率（Lite） | 使用判定点（if/while/for）的分支结果命中率近似条件覆盖。 |
| 路径覆盖率（Lite） | 使用圈复杂度作为基础路径目标；以“单测粒度的执行签名”估计已观测路径。 |
| d-u覆盖率（Lite） | 基于函数内变量定义/使用的静态候选对与动态命中对做比例统计。 |
````

---

## 7. AI vs 手工 对比表（自动生成，完整）

````markdown
# V4-Lite 指标对比（AI vs 手工）

## 1. 对比对象

| 项目 | 内容 |
|---|---|
| 左侧方案 | `AI_V4_Lite` |
| 右侧方案 | `Manual_Baseline` |
| 左侧模块 | `E:\Homework\SoftwareTest\Assignment1\soft-test-assignment1\whitebox_target\order_checkout.py` |
| 右侧模块 | `E:\Homework\SoftwareTest\Assignment1\soft-test-assignment1\whitebox_target\order_checkout.py` |

---

## 2. 总体指标对比

| 指标 | AI_V4_Lite | Manual_Baseline | 差值（右-左, pp） |
|---|---:|---:|---:|
| 语句覆盖率 | 92.04% | 100.0% | 7.96 |
| 分支覆盖率 | 84.85% | 100.0% | 15.15 |
| 条件覆盖率（Lite） | 84.85% | 100.0% | 15.15 |
| 路径覆盖率（Lite） | 60.42% | 81.25% | 20.83 |
| d-u覆盖率（Lite） | 94.64% | 94.64% | 0.0 |

---

## 3. 统计口径

| 指标 | 口径说明 |
|---|---|
| 条件覆盖率（Lite） | 判定点分支结果命中率近似条件覆盖。 |
| 路径覆盖率（Lite） | 以圈复杂度作目标路径，按单测执行签名估计观测路径。 |
| d-u覆盖率（Lite） | 静态候选 def-use 对 与 动态命中对 的比例。 |
````

---

## 8. 归档结论

| 结论项 | 内容 |
|---|---|
| 自动化能力 | 工具已支持“AI测试方案/手工方案”同口径五指标自动对比 |
| 当前对比结论 | 手工基线在语句/分支/条件/路径（Lite）上领先；d-u（Lite）两者持平 |
| 方法价值 | AI流程在快速生成与归档方面优势明显，手工方案在定向覆盖优化方面更强 |
| 可提交性 | 本归档可直接作为“传统 vs AI”对比证据材料提交 |

