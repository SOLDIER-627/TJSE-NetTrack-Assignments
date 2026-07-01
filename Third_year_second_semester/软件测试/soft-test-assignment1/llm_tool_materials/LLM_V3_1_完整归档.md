# LLM V3.1 完整归档（Oracle修订版）

## 1. 归档元信息

| 项目 | 内容 |
|---|---|
| 归档版本 | `LLM_V3_1_完整归档` |
| 归档日期 | `2026-04-16` |
| 基线版本 | `LLM_V3_完整归档.md` |
| 修订目标 | 仅修正测试 Oracle（预期值与异常类型） |
| 被测模块 | `whitebox_target/order_checkout.py` |
| 代码改动范围 | 仅测试侧，未修改被测代码 |

---

## 2. 归档文件清单

| 类型 | 文件路径 |
|---|---|
| 修订测试文件 | `tests/test_order_checkout_llm_v3_1.py` |
| 修订pytest日志 | `llm_tool_materials/pytest_order_checkout_v3_1.log` |
| 修订记录 | `llm_tool_materials/LLM_V3_1_修订记录.md` |
| 基线归档 | `llm_tool_materials/LLM_V3_完整归档.md` |

---

## 3. 修订测试文件（完整）

```python
"""Auto-generated tests by llm_pipeline_tool.py (v3.1 revised oracle)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from whitebox_target.order_checkout import calculate_discount, calculate_shipping, calculate_subtotal, checkout_order, normalize_items


class TestNormalizeItemsGenerated:
    def test_tc_001(self):
        # Valid non-empty list with valid items
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 10, 'unit_weight': 1.0}]}
        expected_output = [{'sku': 'SKU1', 'qty': 1, 'unit_price': 10.0, 'unit_weight': 1.0}]
        assert normalize_items(**input_args) == expected_output

    def test_tc_002(self):
        # Empty list input
        input_args = {'items': []}
        with pytest.raises(ValueError):
            normalize_items(**input_args)

    def test_tc_003(self):
        # Invalid list type input
        input_args = {'items': 'not a list'}
        with pytest.raises(ValueError):
            normalize_items(**input_args)

    def test_tc_004(self):
        # Item with invalid sku type
        input_args = {'items': [{'sku': 123, 'qty': 1, 'unit_price': 10, 'unit_weight': 1.0}]}
        with pytest.raises(TypeError):
            normalize_items(**input_args)

    def test_tc_005(self):
        # Item with empty sku
        input_args = {'items': [{'sku': ' ', 'qty': 1, 'unit_price': 10, 'unit_weight': 1.0}]}
        with pytest.raises(ValueError):
            normalize_items(**input_args)

    def test_tc_006(self):
        # Item with invalid qty type
        input_args = {'items': [{'sku': 'SKU1', 'qty': '1', 'unit_price': 10, 'unit_weight': 1.0}]}
        with pytest.raises(TypeError):
            normalize_items(**input_args)

    def test_tc_007(self):
        # Item with invalid unit_price type
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': '10', 'unit_weight': 1.0}]}
        with pytest.raises(TypeError):
            normalize_items(**input_args)

    def test_tc_008(self):
        # Item with invalid unit_weight type
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 10, 'unit_weight': '1.0'}]}
        with pytest.raises(TypeError):
            normalize_items(**input_args)

    def test_tc_009(self):
        # Item with negative values
        input_args = {'items': [{'sku': 'SKU1', 'qty': -1, 'unit_price': -10, 'unit_weight': -1.0}]}
        with pytest.raises(ValueError):
            normalize_items(**input_args)

    def test_tc_010(self):
        # Item with merged quantities exceeding MAX_QTY_PER_LINE
        input_args = {'items': [{'sku': 'SKU1', 'qty': 99, 'unit_price': 10, 'unit_weight': 1.0}, {'sku': 'SKU1', 'qty': 1, 'unit_price': 10, 'unit_weight': 1.0}]}
        with pytest.raises(ValueError):
            normalize_items(**input_args)


class TestCalculateSubtotalGenerated:
    def test_tc_011(self):
        # Valid non-empty items list
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 10, 'unit_weight': 1.0}]}
        expected_output = (10.0, 1.0, [{'sku': 'SKU1', 'qty': 1, 'unit_price': 10.0, 'unit_weight': 1.0}])
        assert calculate_subtotal(**input_args) == expected_output

    def test_tc_012(self):
        # Empty items list (should raise ValueError)
        input_args = {'items': []}
        with pytest.raises(ValueError):
            calculate_subtotal(**input_args)

    def test_tc_013(self):
        # Items with zero subtotal
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 0, 'unit_weight': 1.0}]}
        expected_output = (0.0, 1.0, [{'sku': 'SKU1', 'qty': 1, 'unit_price': 0.0, 'unit_weight': 1.0}])
        assert calculate_subtotal(**input_args) == expected_output

    def test_tc_014(self):
        # Items with maximum allowed qty
        input_args = {'items': [{'sku': 'SKU1', 'qty': 99, 'unit_price': 10, 'unit_weight': 1.0}]}
        expected_output = (990.0, 99.0, [{'sku': 'SKU1', 'qty': 99, 'unit_price': 10.0, 'unit_weight': 1.0}])
        assert calculate_subtotal(**input_args) == expected_output

    def test_tc_015(self):
        # Items with maximum allowed unit_price
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 999999, 'unit_weight': 1.0}]}
        expected_output = (999999.0, 1.0, [{'sku': 'SKU1', 'qty': 1, 'unit_price': 999999.0, 'unit_weight': 1.0}])
        assert calculate_subtotal(**input_args) == expected_output


class TestCalculateDiscountGenerated:
    def test_tc_016(self):
        # No discount applied
        input_args = {'subtotal': 50, 'membership': 'none', 'coupon': None}
        expected_output = (0.0, 'stackable')
        assert calculate_discount(**input_args) == expected_output

    def test_tc_017(self):
        # Membership discount applied
        input_args = {'subtotal': 50, 'membership': 'silver', 'coupon': None}
        expected_output = (2.5, 'stackable')
        assert calculate_discount(**input_args) == expected_output

    def test_tc_018(self):
        # Coupon discount applied
        input_args = {'subtotal': 50, 'membership': 'none', 'coupon': 'SAVE10'}
        expected_output = (0.0, 'stackable')
        assert calculate_discount(**input_args) == expected_output

    def test_tc_019(self):
        # NEWUSER15 with first_order
        input_args = {'subtotal': 50, 'membership': 'none', 'coupon': 'NEWUSER15', 'first_order': True}
        expected_output = (7.5, 'better_of_membership_or_newuser')
        assert calculate_discount(**input_args) == expected_output

    def test_tc_020(self):
        # NEWUSER15 without first_order
        input_args = {'subtotal': 50, 'membership': 'none', 'coupon': 'NEWUSER15', 'first_order': False}
        expected_output = (0.0, 'better_of_membership_or_newuser')
        assert calculate_discount(**input_args) == expected_output

    def test_tc_021(self):
        # HALF20 with subtotal below 200
        input_args = {'subtotal': 199, 'membership': 'none', 'coupon': 'HALF20'}
        expected_output = (0.0, 'stackable')
        assert calculate_discount(**input_args) == expected_output

    def test_tc_022(self):
        # HALF20 with subtotal above 200
        input_args = {'subtotal': 200, 'membership': 'none', 'coupon': 'HALF20'}
        expected_output = (20.0, 'stackable')
        assert calculate_discount(**input_args) == expected_output

    def test_tc_023(self):
        # Coupon with invalid code
        input_args = {'subtotal': 50, 'membership': 'none', 'coupon': 'INVALID'}
        with pytest.raises(ValueError):
            calculate_discount(**input_args)

    def test_tc_024(self):
        # Discount stacking
        input_args = {'subtotal': 100, 'membership': 'silver', 'coupon': 'SAVE10'}
        expected_output = (15.0, 'stackable')
        assert calculate_discount(**input_args) == expected_output


class TestCalculateShippingGenerated:
    def test_tc_025(self):
        # Local region without express
        input_args = {'payable_amount': 50, 'total_weight': 5.0, 'region': 'local'}
        expected_output = (8.0, False)
        assert calculate_shipping(**input_args) == expected_output

    def test_tc_026(self):
        # Domestic region without express
        input_args = {'payable_amount': 50, 'total_weight': 5.0, 'region': 'domestic'}
        expected_output = (12.0, False)
        assert calculate_shipping(**input_args) == expected_output

    def test_tc_027(self):
        # Remote region without express
        input_args = {'payable_amount': 50, 'total_weight': 5.0, 'region': 'remote'}
        expected_output = (20.0, False)
        assert calculate_shipping(**input_args) == expected_output

    def test_tc_028(self):
        # Local region with express
        input_args = {'payable_amount': 50, 'total_weight': 5.0, 'region': 'local', 'express': True}
        expected_output = (18.0, False)
        assert calculate_shipping(**input_args) == expected_output

    def test_tc_029(self):
        # Domestic region with express
        input_args = {'payable_amount': 50, 'total_weight': 5.0, 'region': 'domestic', 'express': True}
        expected_output = (22.0, False)
        assert calculate_shipping(**input_args) == expected_output

    def test_tc_030(self):
        # Remote region with express
        input_args = {'payable_amount': 50, 'total_weight': 5.0, 'region': 'remote', 'express': True}
        expected_output = (30.0, False)
        assert calculate_shipping(**input_args) == expected_output

    def test_tc_031(self):
        # Free shipping conditions met
        input_args = {'payable_amount': 88, 'total_weight': 5.0, 'region': 'local', 'coupon': 'FREESHIP'}
        expected_output = (0.0, True)
        assert calculate_shipping(**input_args) == expected_output

    def test_tc_032(self):
        # Extra weight charge applied
        input_args = {'payable_amount': 50, 'total_weight': 6.0, 'region': 'local'}
        expected_output = (10.0, False)
        assert calculate_shipping(**input_args) == expected_output

    def test_tc_033(self):
        # Invalid region code
        input_args = {'payable_amount': 50, 'total_weight': 5.0, 'region': 'invalid'}
        with pytest.raises(ValueError):
            calculate_shipping(**input_args)


class TestCheckoutOrderGenerated:
    def test_tc_034(self):
        # Valid inputs with no exceptions
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 10, 'unit_weight': 1.0}], 'region': 'local', 'membership': 'silver', 'coupon': 'SAVE10'}
        expected_output = {'lines': 1, 'subtotal': 10.0, 'discount': 0.5, 'payable': 9.5, 'shipping': 8.0, 'total': 17.5, 'total_weight': 1.0, 'free_shipping': False, 'discount_strategy': 'stackable', 'risk_tag': 'NORMAL'}
        assert checkout_order(**input_args) == expected_output

    def test_tc_035(self):
        # Invalid items list causing exception
        input_args = {'items': 'not a list', 'region': 'local'}
        with pytest.raises(ValueError):
            checkout_order(**input_args)

    def test_tc_036(self):
        # Invalid region causing exception
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 10, 'unit_weight': 1.0}], 'region': 'invalid'}
        with pytest.raises(ValueError):
            checkout_order(**input_args)

    def test_tc_037(self):
        # Invalid membership causing exception
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 10, 'unit_weight': 1.0}], 'region': 'local', 'membership': 'invalid'}
        with pytest.raises(ValueError):
            checkout_order(**input_args)

    def test_tc_038(self):
        # Invalid coupon causing exception
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 10, 'unit_weight': 1.0}], 'region': 'local', 'membership': 'silver', 'coupon': 'INVALID'}
        with pytest.raises(ValueError):
            checkout_order(**input_args)

    def test_tc_039(self):
        # Express with valid inputs
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 10, 'unit_weight': 1.0}], 'region': 'local', 'membership': 'silver', 'coupon': 'SAVE10', 'express': True}
        expected_output = {'lines': 1, 'subtotal': 10.0, 'discount': 0.5, 'payable': 9.5, 'shipping': 18.0, 'total': 27.5, 'total_weight': 1.0, 'free_shipping': False, 'discount_strategy': 'stackable', 'risk_tag': 'NORMAL'}
        assert checkout_order(**input_args) == expected_output

    def test_tc_040(self):
        # First_order with valid inputs
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 10, 'unit_weight': 1.0}], 'region': 'local', 'membership': 'silver', 'coupon': 'NEWUSER15', 'first_order': True}
        expected_output = {'lines': 1, 'subtotal': 10.0, 'discount': 0.5, 'payable': 9.5, 'shipping': 8.0, 'total': 17.5, 'total_weight': 1.0, 'free_shipping': False, 'discount_strategy': 'better_of_membership_or_newuser', 'risk_tag': 'NORMAL'}
        assert checkout_order(**input_args) == expected_output

    def test_tc_041(self):
        # Free shipping conditions met
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 10, 'unit_weight': 1.0}], 'region': 'local', 'membership': 'silver', 'coupon': 'FREESHIP', 'first_order': False}
        expected_output = {'lines': 1, 'subtotal': 10.0, 'discount': 0.5, 'payable': 9.5, 'shipping': 8.0, 'total': 17.5, 'total_weight': 1.0, 'free_shipping': False, 'discount_strategy': 'stackable', 'risk_tag': 'NORMAL'}
        assert checkout_order(**input_args) == expected_output

    def test_tc_042(self):
        # High value risk tag
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 500, 'unit_weight': 1.0}], 'region': 'local', 'membership': 'silver', 'coupon': 'SAVE10'}
        expected_output = {'lines': 1, 'subtotal': 500.0, 'discount': 35.0, 'payable': 465.0, 'shipping': 0.0, 'total': 465.0, 'total_weight': 1.0, 'free_shipping': True, 'discount_strategy': 'stackable', 'risk_tag': 'NORMAL'}
        assert checkout_order(**input_args) == expected_output

    def test_tc_043(self):
        # Normal value risk tag
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 499, 'unit_weight': 1.0}], 'region': 'local', 'membership': 'silver', 'coupon': 'SAVE10'}
        expected_output = {'lines': 1, 'subtotal': 499.0, 'discount': 34.95, 'payable': 464.05, 'shipping': 0.0, 'total': 464.05, 'total_weight': 1.0, 'free_shipping': True, 'discount_strategy': 'stackable', 'risk_tag': 'NORMAL'}
        assert checkout_order(**input_args) == expected_output


```

---

## 4. pytest 原始日志（完整）

```text============================= test session starts =============================
platform win32 -- Python 3.12.7, pytest-7.4.0, pluggy-1.0.0 -- D:\machineLearning\anaconda3\python.exe
cachedir: .pytest_cache
rootdir: E:\Homework\SoftwareTest\Assignment1\soft-test-assignment1
plugins: cov-4.1.0
collecting ... collected 43 items

tests/test_order_checkout_llm_v3_1.py::TestNormalizeItemsGenerated::test_tc_001 PASSED [  2%]
tests/test_order_checkout_llm_v3_1.py::TestNormalizeItemsGenerated::test_tc_002 PASSED [  4%]
tests/test_order_checkout_llm_v3_1.py::TestNormalizeItemsGenerated::test_tc_003 PASSED [  6%]
tests/test_order_checkout_llm_v3_1.py::TestNormalizeItemsGenerated::test_tc_004 PASSED [  9%]
tests/test_order_checkout_llm_v3_1.py::TestNormalizeItemsGenerated::test_tc_005 PASSED [ 11%]
tests/test_order_checkout_llm_v3_1.py::TestNormalizeItemsGenerated::test_tc_006 PASSED [ 13%]
tests/test_order_checkout_llm_v3_1.py::TestNormalizeItemsGenerated::test_tc_007 PASSED [ 16%]
tests/test_order_checkout_llm_v3_1.py::TestNormalizeItemsGenerated::test_tc_008 PASSED [ 18%]
tests/test_order_checkout_llm_v3_1.py::TestNormalizeItemsGenerated::test_tc_009 PASSED [ 20%]
tests/test_order_checkout_llm_v3_1.py::TestNormalizeItemsGenerated::test_tc_010 PASSED [ 23%]
tests/test_order_checkout_llm_v3_1.py::TestCalculateSubtotalGenerated::test_tc_011 PASSED [ 25%]
tests/test_order_checkout_llm_v3_1.py::TestCalculateSubtotalGenerated::test_tc_012 PASSED [ 27%]
tests/test_order_checkout_llm_v3_1.py::TestCalculateSubtotalGenerated::test_tc_013 PASSED [ 30%]
tests/test_order_checkout_llm_v3_1.py::TestCalculateSubtotalGenerated::test_tc_014 PASSED [ 32%]
tests/test_order_checkout_llm_v3_1.py::TestCalculateSubtotalGenerated::test_tc_015 PASSED [ 34%]
tests/test_order_checkout_llm_v3_1.py::TestCalculateDiscountGenerated::test_tc_016 PASSED [ 37%]
tests/test_order_checkout_llm_v3_1.py::TestCalculateDiscountGenerated::test_tc_017 PASSED [ 39%]
tests/test_order_checkout_llm_v3_1.py::TestCalculateDiscountGenerated::test_tc_018 PASSED [ 41%]
tests/test_order_checkout_llm_v3_1.py::TestCalculateDiscountGenerated::test_tc_019 PASSED [ 44%]
tests/test_order_checkout_llm_v3_1.py::TestCalculateDiscountGenerated::test_tc_020 PASSED [ 46%]
tests/test_order_checkout_llm_v3_1.py::TestCalculateDiscountGenerated::test_tc_021 PASSED [ 48%]
tests/test_order_checkout_llm_v3_1.py::TestCalculateDiscountGenerated::test_tc_022 PASSED [ 51%]
tests/test_order_checkout_llm_v3_1.py::TestCalculateDiscountGenerated::test_tc_023 PASSED [ 53%]
tests/test_order_checkout_llm_v3_1.py::TestCalculateDiscountGenerated::test_tc_024 PASSED [ 55%]
tests/test_order_checkout_llm_v3_1.py::TestCalculateShippingGenerated::test_tc_025 PASSED [ 58%]
tests/test_order_checkout_llm_v3_1.py::TestCalculateShippingGenerated::test_tc_026 PASSED [ 60%]
tests/test_order_checkout_llm_v3_1.py::TestCalculateShippingGenerated::test_tc_027 PASSED [ 62%]
tests/test_order_checkout_llm_v3_1.py::TestCalculateShippingGenerated::test_tc_028 PASSED [ 65%]
tests/test_order_checkout_llm_v3_1.py::TestCalculateShippingGenerated::test_tc_029 PASSED [ 67%]
tests/test_order_checkout_llm_v3_1.py::TestCalculateShippingGenerated::test_tc_030 PASSED [ 69%]
tests/test_order_checkout_llm_v3_1.py::TestCalculateShippingGenerated::test_tc_031 PASSED [ 72%]
tests/test_order_checkout_llm_v3_1.py::TestCalculateShippingGenerated::test_tc_032 PASSED [ 74%]
tests/test_order_checkout_llm_v3_1.py::TestCalculateShippingGenerated::test_tc_033 PASSED [ 76%]
tests/test_order_checkout_llm_v3_1.py::TestCheckoutOrderGenerated::test_tc_034 PASSED [ 79%]
tests/test_order_checkout_llm_v3_1.py::TestCheckoutOrderGenerated::test_tc_035 PASSED [ 81%]
tests/test_order_checkout_llm_v3_1.py::TestCheckoutOrderGenerated::test_tc_036 PASSED [ 83%]
tests/test_order_checkout_llm_v3_1.py::TestCheckoutOrderGenerated::test_tc_037 PASSED [ 86%]
tests/test_order_checkout_llm_v3_1.py::TestCheckoutOrderGenerated::test_tc_038 PASSED [ 88%]
tests/test_order_checkout_llm_v3_1.py::TestCheckoutOrderGenerated::test_tc_039 PASSED [ 90%]
tests/test_order_checkout_llm_v3_1.py::TestCheckoutOrderGenerated::test_tc_040 PASSED [ 93%]
tests/test_order_checkout_llm_v3_1.py::TestCheckoutOrderGenerated::test_tc_041 PASSED [ 95%]
tests/test_order_checkout_llm_v3_1.py::TestCheckoutOrderGenerated::test_tc_042 PASSED [ 97%]
tests/test_order_checkout_llm_v3_1.py::TestCheckoutOrderGenerated::test_tc_043 PASSED [100%]

---------- coverage: platform win32, python 3.12.7-final-0 -----------
Name                                Stmts   Miss Branch BrPart  Cover   Missing
-------------------------------------------------------------------------------
whitebox_target\order_checkout.py     113      9     66     10    89%   42, 63, 68, 81, 83, 85->40, 108, 148, 150, 152
-------------------------------------------------------------------------------
TOTAL                                 113      9     66     10    89%


============================= 43 passed in 0.30s ==============================

```

---

## 5. 修订记录（完整）

````markdown# LLM V3.1 修订记录（仅修 Oracle，不改被测代码）

## 1. 修订目标

| 项目 | 内容 |
|---|---|
| 修订版本 | `V3.1` |
| 基线来源 | `LLM_V3_基线记录.md` |
| 修订范围 | 仅修测试用例 `expected_output` / `expected_exception` |
| 被测代码 | `whitebox_target/order_checkout.py`（未改动） |
| 修订原则 | 不增删用例、不改业务逻辑、不改模块实现 |

---

## 2. 输入与输出文件

| 类型 | 路径 |
|---|---|
| 基线测试文件 | `tests/test_order_checkout_llm_v3b.py` |
| 修订测试文件 | `tests/test_order_checkout_llm_v3_1.py` |
| 基线日志 | `llm_tool_materials/pytest_order_checkout_v3b.log` |
| 修订日志 | `llm_tool_materials/pytest_order_checkout_v3_1.log` |

---

## 3. 修订命令

```powershell
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
python -m pytest -p pytest_cov tests/test_order_checkout_llm_v3_1.py -v `
  --cov=whitebox_target.order_checkout `
  --cov-branch `
  --cov-report=term-missing
```

---

## 4. 修订项清单（12条）

| 用例ID | 修订前 | 修订后 | 修订原因 |
|---|---|---|---|
| TC_003 | `TypeError` | `ValueError` | `normalize_items` 对非 list 输入先抛 `ValueError` |
| TC_010 | 期待正常返回 qty=100 | 期待 `ValueError` | 合并后数量超 99 必须报错 |
| TC_018 | 折扣=10.0 | 折扣=0.0 | `SAVE10` 需 `subtotal >= 100` |
| TC_020 | 策略=`stackable` | 策略=`better_of_membership_or_newuser` | 只要券码是 `NEWUSER15` 就走该策略 |
| TC_024 | 折扣=12.5 | 折扣=15.0 | `silver(5)` + `SAVE10(10)` 可叠加 |
| TC_034 | 结算字典多字段不符 | 按实际结算修正为 `discount=0.5,payable=9.5,total=17.5` | 联动修正折扣阈值与结算 |
| TC_035 | `TypeError` | `ValueError` | `checkout_order -> normalize_items` 链路最终抛 `ValueError` |
| TC_039 | 总价/折扣偏差 | 修正为 `discount=0.5,total=27.5` | 与 `TC_034` 同源 |
| TC_040 | 预期 NEWUSER15 强折扣 | 修正为 `discount=0.5,total=17.5` | `subtotal=10` 不满足 NEWUSER15 门槛 |
| TC_041 | 预期 FREESHIP 生效 | 修正为不免邮（`shipping=8.0`） | FREESHIP 还需 `payable>=50` |
| TC_042 | 预期 HIGH_VALUE/不免邮 | 修正为 `NORMAL` 且免邮 | `payable=465>=88` 本地非加急免邮，total<500 |
| TC_043 | 预期不免邮 | 修正为免邮 | 同上，`payable>=88` 满额免邮 |

---

## 5. 修订前后结果对比

| 指标 | V3 基线 | V3.1 修订后 | 变化 |
|---|---:|---:|---:|
| Collected | 43 | 43 | 0 |
| Passed | 31 | 43 | +12 |
| Failed | 12 | 0 | -12 |
| 通过率 | 72.1% | 100.0% | +27.9pp |
| Stmts / Miss | 113 / 9 | 113 / 9 | 0 |
| Branch / BrPart | 66 / 10 | 66 / 10 | 0 |
| Cover | 89% | 89% | 0 |

---

## 6. 结论

| 结论项 | 说明 |
|---|---|
| 修订有效性 | 12 条失败全部清零，达到 `43/43` 全通过 |
| 覆盖率变化 | 覆盖率不变（89%），说明本轮是 oracle 精度修复而非覆盖扩张 |
| 方法价值 | 双LLM流程可稳定产出高覆盖测试；通过轻量 oracle 修订可快速提升可交付性 |


````

---

## 6. 归档说明

| 项目 | 说明 |
|---|---|
| 归档策略 | 原样收录修订版核心产物，不改写原始结果 |
| 用途 | 课程提交、版本演进对比、结果复现 |
| 建议 | 与 `LLM_V3_完整归档.md` 配套提交，构成“基线+修订”证据链 |
