# LLM V1 完整归档（订单结算模块）

## 1. 归档元信息

| 项目 | 内容 |
|---|---|
| 归档版本 | `LLM V1` |
| 归档日期 | `2026-04-15` |
| 目标模块 | `whitebox_target/order_checkout.py` |
| 模块导入路径 | `whitebox_target.order_checkout` |
| 需求文档 | `docs/中等复杂案例-订单结算需求.md` |
| LLM 接口 | `https://api.siliconflow.cn/v1/chat/completions` |
| LLM 模型 | `THUDM/GLM-4-9B-0414`（按 generate 阶段日志记录） |
| Prompt 文件 | `llm_tool_materials/generated_prompt_order_checkout.md` |
| LLM 原始输出文件 | `llm_tool_materials/llm_output_order_checkout.md` |
| 生成测试文件 | `tests/test_order_checkout_llm.py` |
| 本次测试命令 | `python -m pytest tests/test_order_checkout_llm.py -v`（执行时设置 `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`） |
| 本次测试结果 | `40` 条用例：`32 passed`，`8 failed` |

---

## 2. Prompt 全文（原文归档）

````markdown
You are a professional white-box testing assistant.
Analyze the Python module below and generate test cases targeting
full statement coverage and branch coverage.

Requirements:
1. Analyze control flow for each function.
2. Generate edge-case aware test cases.
3. Return output in JSON with this structure:
   {
     "module": "<module_import_path>",
     "functions": [
       {
         "name": "<function_name>",
         "analysis": {
           "total_statements": <int>,
           "total_branches": <int>,
           "control_flow_summary": "<string>"
         },
         "test_cases": [
           {
             "id": "TC_001",
             "description": "<string>",
             "input": {"arg1": <value>},
             "expected_output": <value>,
             "expected_exception": <string or null>
           }
         ]
       }
     ],
     "coverage_summary": {
       "statement_coverage_target": "100%",
       "branch_coverage_target": "100%"
     }
   }

Target module path: E:/Homework/SoftwareTest/Assignment1/soft-test-assignment1/whitebox_target/order_checkout.py
Suggested import path: whitebox_target.order_checkout
Language: python

System requirements / specification:
[Source: E:/Homework/SoftwareTest/Assignment1/soft-test-assignment1/docs/中等复杂案例-订单结算需求.md]
# 中等复杂案例：订单结算模块需求说明

## 1. 模块目标

实现一个订单结算模块，根据商品明细、会员等级、优惠券、配送区域和配送方式计算最终应付金额。

---

## 2. 输入定义

### 2.1 商品明细 `items`

`items` 为非空列表，每个元素是字典，字段如下：

| 字段 | 类型 | 规则 |
|---|---|---|
| `sku` | `str` | 必填，去除首尾空格后不能为空 |
| `qty` | `int` | 必填，1~99 |
| `unit_price` | `int/float` | 必填，>= 0 |
| `unit_weight` | `int/float` | 可选，默认 0，>= 0 |

同一个 `sku`（忽略大小写）应合并数量。

### 2.2 其他输入

| 参数 | 类型 | 规则 |
|---|---|---|
| `region` | `str` | `local` / `domestic` / `remote` |
| `membership` | `str` | `none` / `silver` / `gold` / `vip` |
| `coupon` | `str or None` | `SAVE10` / `NEWUSER15` / `HALF20` / `FREESHIP` / `NO_DISCOUNT` |
| `express` | `bool` | 是否加急 |
| `first_order` | `bool` | 是否首单 |

---

## 3. 业务规则

### 3.1 小计与重量

- 小计 `subtotal = sum(qty * unit_price)`
- 总重量 `total_weight = sum(qty * unit_weight)`

### 3.2 折扣规则

会员折扣（按小计）：

- `none`: 0%
- `silver`: 5%
- `gold`: 10%
- `vip`: 15%

优惠券规则：

- `SAVE10`: 小计 >= 100 减 10
- `NEWUSER15`: 首单且小计 >= 50，减 15%
- `HALF20`: 小计 >= 200，打 5 折但最多减 20
- `FREESHIP`: 仅影响运费，不直接减商品金额
- `NO_DISCOUNT`: 不减免

叠加规则：

- 默认会员折扣与优惠券折扣可叠加
- 但 `NEWUSER15` 与会员折扣不可叠加，取二者较大值
- 总折扣不得超过小计

### 3.3 运费规则

基础运费：

- `local`: 8
- `domestic`: 12
- `remote`: 20

附加规则：

- `express=True` 额外 +10
- 总重量 > 5kg，每超 1kg（向上取整）额外 +2

免邮规则：

- 满 88 免邮（仅 `local/domestic` 且非加急）
- 或使用 `FREESHIP` 且应付商品金额 >= 50 且非加急
- `remote` 区域不享受“满88免邮”规则

### 3.4 风险标识

- 最终总价 `total >= 500` 标记 `HIGH_VALUE`
- 否则标记 `NORMAL`

---

## 4. 输出字段

输出为字典，包含：

| 字段 | 含义 |
|---|---|
| `lines` | 合并后商品行数 |
| `subtotal` | 商品小计 |
| `discount` | 总折扣 |
| `payable` | 折后商品金额 |
| `shipping` | 运费 |
| `total` | 最终总价 |
| `total_weight` | 总重量 |
| `free_shipping` | 是否免邮 |
| `discount_strategy` | 折扣策略（`stackable` 或 `better_of_membership_or_newuser`） |
| `risk_tag` | 风险等级（`HIGH_VALUE` / `NORMAL`） |

---

## 5. 建议测试重点

- 输入校验：空列表、非法类型、边界数量、负价格、负重量
- 分支覆盖：每种优惠券路径、每种会员路径、免邮与不免邮路径
- 边界值：小计 49/50、87.99/88、99/100、199/200
- 组合场景：会员 + 优惠券 + 加急 + 超重

Module code:
```python
"""
中等复杂度白盒测试目标：订单结算模块。

该模块包含：
- 输入标准化与校验
- 折扣计算（会员 + 优惠券）
- 运费计算（地区 + 加急 + 重量）
- 最终结算
"""

from __future__ import annotations

import math

MAX_QTY_PER_LINE = 99
MEMBERSHIP_DISCOUNT = {
    "none": 0.0,
    "silver": 0.05,
    "gold": 0.10,
    "vip": 0.15,
}
SHIPPING_BASE = {
    "local": 8.0,
    "domestic": 12.0,
    "remote": 20.0,
}


def _round2(value: float) -> float:
    # Avoid floating-point artifacts (e.g. 9.9999999).
    return round(value + 1e-9, 2)


def normalize_items(items: list[dict]) -> list[dict]:
    if not isinstance(items, list) or not items:
        raise ValueError("items must be a non-empty list")

    merged: dict[str, dict] = {}

    for item in items:
        if not isinstance(item, dict):
            raise TypeError("each item must be a dict")

        sku_raw = item.get("sku")
        qty = item.get("qty")
        unit_price = item.get("unit_price")
        unit_weight = item.get("unit_weight", 0.0)

        if not isinstance(sku_raw, str):
            raise TypeError("sku must be a string")
        sku = sku_raw.strip().upper()
        if not sku:
            raise ValueError("sku cannot be empty")

        if not isinstance(qty, int):
            raise TypeError("qty must be an integer")
        if qty <= 0 or qty > MAX_QTY_PER_LINE:
            raise ValueError("qty must be within 1..99")

        if not isinstance(unit_price, (int, float)):
            raise TypeError("unit_price must be numeric")
        if unit_price < 0:
            raise ValueError("unit_price must be >= 0")

        if not isinstance(unit_weight, (int, float)):
            raise TypeError("unit_weight must be numeric")
        if unit_weight < 0:
            raise ValueError("unit_weight must be >= 0")

        if sku not in merged:
            merged[sku] = {
                "sku": sku,
                "qty": qty,
                "unit_price": float(unit_price),
                "unit_weight": float(unit_weight),
            }
            continue

        existing = merged[sku]
        if existing["unit_price"] != float(unit_price):
            raise ValueError("same sku must keep identical unit_price")
        if existing["unit_weight"] != float(unit_weight):
            raise ValueError("same sku must keep identical unit_weight")
        existing["qty"] += qty
        if existing["qty"] > MAX_QTY_PER_LINE:
            raise ValueError("merged qty exceeds 99")

    return list(merged.values())


def calculate_subtotal(items: list[dict]) -> tuple[float, float, list[dict]]:
    normalized = normalize_items(items)
    subtotal = 0.0
    total_weight = 0.0
    for line in normalized:
        subtotal += line["qty"] * line["unit_price"]
        total_weight += line["qty"] * line["unit_weight"]
    return _round2(subtotal), _round2(total_weight), normalized


def calculate_discount(
    subtotal: float,
    membership: str = "none",
    coupon: str | None = None,
    first_order: bool = False,
) -> tuple[float, str]:
    if subtotal < 0:
        raise ValueError("subtotal must be >= 0")

    member = membership.strip().lower()
    if member not in MEMBERSHIP_DISCOUNT:
        raise ValueError("invalid membership")

    membership_discount = subtotal * MEMBERSHIP_DISCOUNT[member]

    coupon_discount = 0.0
    coupon_code = (coupon or "").strip().upper()
    if coupon_code == "SAVE10":
        coupon_discount = 10.0 if subtotal >= 100 else 0.0
    elif coupon_code == "NEWUSER15":
        coupon_discount = subtotal * 0.15 if first_order and subtotal >= 50 else 0.0
    elif coupon_code == "HALF20":
        coupon_discount = min(subtotal * 0.5, 20.0) if subtotal >= 200 else 0.0
    elif coupon_code in ("", "NO_DISCOUNT", "FREESHIP"):
        coupon_discount = 0.0
    else:
        raise ValueError("unknown coupon")

    if coupon_code == "NEWUSER15":
        total_discount = max(membership_discount, coupon_discount)
        strategy = "better_of_membership_or_newuser"
    else:
        total_discount = membership_discount + coupon_discount
        strategy = "stackable"

    total_discount = min(total_discount, subtotal)
    return _round2(total_discount), strategy


def calculate_shipping(
    payable_amount: float,
    total_weight: float,
    region: str,
    express: bool = False,
    coupon: str | None = None,
) -> tuple[float, bool]:
    if payable_amount < 0:
        raise ValueError("payable_amount must be >= 0")
    if total_weight < 0:
        raise ValueError("total_weight must be >= 0")
    if not isinstance(region, str):
        raise TypeError("region must be a string")

    region_key = region.strip().lower()
    if region_key not in SHIPPING_BASE:
        raise ValueError("invalid region")

    shipping = SHIPPING_BASE[region_key]
    if express:
        shipping += 10.0
    if total_weight > 5:
        shipping += math.ceil(total_weight - 5) * 2.0

    coupon_code = (coupon or "").strip().upper()
    free_shipping = False
    if not express:
        if payable_amount >= 88 and region_key != "remote":
            free_shipping = True
        if coupon_code == "FREESHIP" and payable_amount >= 50:
            free_shipping = True

    if free_shipping:
        shipping = 0.0
    return _round2(shipping), free_shipping


def checkout_order(
    items: list[dict],
    region: str,
    membership: str = "none",
    coupon: str | None = None,
    express: bool = False,
    first_order: bool = False,
) -> dict:
    subtotal, total_weight, normalized = calculate_subtotal(items)
    discount, discount_strategy = calculate_discount(
        subtotal=subtotal,
        membership=membership,
        coupon=coupon,
        first_order=first_order,
    )
    payable = max(subtotal - discount, 0.0)
    shipping, free_shipping = calculate_shipping(
        payable_amount=payable,
        total_weight=total_weight,
        region=region,
        express=express,
        coupon=coupon,
    )
    total = _round2(payable + shipping)

    risk_tag = "HIGH_VALUE" if total >= 500 else "NORMAL"
    return {
        "lines": len(normalized),
        "subtotal": _round2(subtotal),
        "discount": _round2(discount),
        "payable": _round2(payable),
        "shipping": shipping,
        "total": total,
        "total_weight": _round2(total_weight),
        "free_shipping": free_shipping,
        "discount_strategy": discount_strategy,
        "risk_tag": risk_tag,
    }

```
````

---

## 3. 测试执行日志全文（原文归档）

```text
============================= test session starts =============================
platform win32 -- Python 3.12.7, pytest-7.4.0, pluggy-1.0.0 -- D:\machineLearning\anaconda3\python.exe
cachedir: .pytest_cache
rootdir: E:\Homework\SoftwareTest\Assignment1\soft-test-assignment1
collecting ... collected 40 items

tests/test_order_checkout_llm.py::TestRound2Generated::test_tc_001 PASSED [  2%]
tests/test_order_checkout_llm.py::TestRound2Generated::test_tc_002 PASSED [  5%]
tests/test_order_checkout_llm.py::TestRound2Generated::test_tc_003 PASSED [  7%]
tests/test_order_checkout_llm.py::TestNormalizeItemsGenerated::test_tc_101 PASSED [ 10%]
tests/test_order_checkout_llm.py::TestNormalizeItemsGenerated::test_tc_102 PASSED [ 12%]
tests/test_order_checkout_llm.py::TestNormalizeItemsGenerated::test_tc_103 FAILED [ 15%]
tests/test_order_checkout_llm.py::TestNormalizeItemsGenerated::test_tc_104 PASSED [ 17%]
tests/test_order_checkout_llm.py::TestNormalizeItemsGenerated::test_tc_105 PASSED [ 20%]
tests/test_order_checkout_llm.py::TestNormalizeItemsGenerated::test_tc_106 PASSED [ 22%]
tests/test_order_checkout_llm.py::TestNormalizeItemsGenerated::test_tc_107 PASSED [ 25%]
tests/test_order_checkout_llm.py::TestNormalizeItemsGenerated::test_tc_108 PASSED [ 27%]
tests/test_order_checkout_llm.py::TestNormalizeItemsGenerated::test_tc_109 PASSED [ 30%]
tests/test_order_checkout_llm.py::TestNormalizeItemsGenerated::test_tc_110 PASSED [ 32%]
tests/test_order_checkout_llm.py::TestNormalizeItemsGenerated::test_tc_111 PASSED [ 35%]
tests/test_order_checkout_llm.py::TestCalculateSubtotalGenerated::test_tc_201 PASSED [ 37%]
tests/test_order_checkout_llm.py::TestCalculateSubtotalGenerated::test_tc_202 FAILED [ 40%]
tests/test_order_checkout_llm.py::TestCalculateDiscountGenerated::test_tc_301 PASSED [ 42%]
tests/test_order_checkout_llm.py::TestCalculateDiscountGenerated::test_tc_302 PASSED [ 45%]
tests/test_order_checkout_llm.py::TestCalculateDiscountGenerated::test_tc_303 PASSED [ 47%]
tests/test_order_checkout_llm.py::TestCalculateDiscountGenerated::test_tc_304 PASSED [ 50%]
tests/test_order_checkout_llm.py::TestCalculateDiscountGenerated::test_tc_305 PASSED [ 52%]
tests/test_order_checkout_llm.py::TestCalculateDiscountGenerated::test_tc_306 PASSED [ 55%]
tests/test_order_checkout_llm.py::TestCalculateDiscountGenerated::test_tc_307 PASSED [ 57%]
tests/test_order_checkout_llm.py::TestCalculateDiscountGenerated::test_tc_308 FAILED [ 60%]
tests/test_order_checkout_llm.py::TestCalculateDiscountGenerated::test_tc_309 FAILED [ 62%]
tests/test_order_checkout_llm.py::TestCalculateDiscountGenerated::test_tc_310 PASSED [ 65%]
tests/test_order_checkout_llm.py::TestCalculateShippingGenerated::test_tc_401 PASSED [ 67%]
tests/test_order_checkout_llm.py::TestCalculateShippingGenerated::test_tc_402 FAILED [ 70%]
tests/test_order_checkout_llm.py::TestCalculateShippingGenerated::test_tc_403 FAILED [ 72%]
tests/test_order_checkout_llm.py::TestCalculateShippingGenerated::test_tc_404 PASSED [ 75%]
tests/test_order_checkout_llm.py::TestCalculateShippingGenerated::test_tc_405 PASSED [ 77%]
tests/test_order_checkout_llm.py::TestCalculateShippingGenerated::test_tc_406 PASSED [ 80%]
tests/test_order_checkout_llm.py::TestCalculateShippingGenerated::test_tc_407 PASSED [ 82%]
tests/test_order_checkout_llm.py::TestCalculateShippingGenerated::test_tc_408 PASSED [ 85%]
tests/test_order_checkout_llm.py::TestCheckoutOrderGenerated::test_tc_501 PASSED [ 87%]
tests/test_order_checkout_llm.py::TestCheckoutOrderGenerated::test_tc_502 FAILED [ 90%]
tests/test_order_checkout_llm.py::TestCheckoutOrderGenerated::test_tc_503 PASSED [ 92%]
tests/test_order_checkout_llm.py::TestCheckoutOrderGenerated::test_tc_504 FAILED [ 95%]
tests/test_order_checkout_llm.py::TestCheckoutOrderGenerated::test_tc_505 PASSED [ 97%]
tests/test_order_checkout_llm.py::TestCheckoutOrderGenerated::test_tc_506 PASSED [100%]

================================== FAILURES ===================================
___________________ TestNormalizeItemsGenerated.test_tc_103 ___________________

self = <test_order_checkout_llm.TestNormalizeItemsGenerated object at 0x000001DC5456C8C0>

    def test_tc_103(self):
        # Test invalid input with non-list type
        input_args = {'items': 'not a list'}
        with pytest.raises(TypeError):
>           normalize_items(**input_args)

tests\test_order_checkout_llm.py:46:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

items = 'not a list'

    def normalize_items(items: list[dict]) -> list[dict]:
        if not isinstance(items, list) or not items:
>           raise ValueError("items must be a non-empty list")
E           ValueError: items must be a non-empty list

whitebox_target\order_checkout.py:36: ValueError
_________________ TestCalculateSubtotalGenerated.test_tc_202 __________________

self = <test_order_checkout_llm.TestCalculateSubtotalGenerated object at 0x000001DC5456D430>

    def test_tc_202(self):
        # Test empty list after normalization
        input_args = {'items': [{'sku': 'SKU1', 'qty': 0, 'unit_price': 10}]}
        expected_output = (0.0, 0.0, [{'sku': 'SKU1', 'qty': 0, 'unit_price': 10.0, 'unit_weight': 0.0}])
>       assert calculate_subtotal(**input_args) == expected_output

tests\test_order_checkout_llm.py:107:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
whitebox_target\order_checkout.py:92: in calculate_subtotal
    normalized = normalize_items(items)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

items = [{'qty': 0, 'sku': 'SKU1', 'unit_price': 10}]

    def normalize_items(items: list[dict]) -> list[dict]:
        if not isinstance(items, list) or not items:
            raise ValueError("items must be a non-empty list")

        merged: dict[str, dict] = {}

        for item in items:
            if not isinstance(item, dict):
                raise TypeError("each item must be a dict")

            sku_raw = item.get("sku")
            qty = item.get("qty")
            unit_price = item.get("unit_price")
            unit_weight = item.get("unit_weight", 0.0)

            if not isinstance(sku_raw, str):
                raise TypeError("sku must be a string")
            sku = sku_raw.strip().upper()
            if not sku:
                raise ValueError("sku cannot be empty")

            if not isinstance(qty, int):
                raise TypeError("qty must be an integer")
            if qty <= 0 or qty > MAX_QTY_PER_LINE:
>               raise ValueError("qty must be within 1..99")
E               ValueError: qty must be within 1..99

whitebox_target\order_checkout.py:58: ValueError
_________________ TestCalculateDiscountGenerated.test_tc_308 __________________

self = <test_order_checkout_llm.TestCalculateDiscountGenerated object at 0x000001DC5456D700>

    def test_tc_308(self):
        # Test discount stacking with membership and SAVE10
        input_args = {'subtotal': 150, 'membership': 'silver', 'coupon': 'SAVE10'}
        expected_output = (15.0, 'stackable')
>       assert calculate_discount(**input_args) == expected_output
E       AssertionError: assert (17.5, 'stackable') == (15.0, 'stackable')
E         At index 0 diff: 17.5 != 15.0
E         Full diff:
E         - (15.0, 'stackable')
E         ?    --
E         + (17.5, 'stackable')
E         ?   ++

tests\test_order_checkout_llm.py:156: AssertionError
_________________ TestCalculateDiscountGenerated.test_tc_309 __________________

self = <test_order_checkout_llm.TestCalculateDiscountGenerated object at 0x000001DC5456D820>

    def test_tc_309(self):
        # Test discount stacking with membership and NEWUSER15
        input_args = {'subtotal': 60, 'membership': 'silver', 'coupon': 'NEWUSER15', 'first_order': True}
        expected_output = (15.0, 'better_of_membership_or_newuser')
>       assert calculate_discount(**input_args) == expected_output
E       AssertionError: assert (9.0, 'better...p_or_newuser') == (15.0, 'bette...p_or_newuser')
E         At index 0 diff: 9.0 != 15.0
E         Full diff:
E         - (15.0, 'better_of_membership_or_newuser')
E         ?  ^^
E         + (9.0, 'better_of_membership_or_newuser')
E         ?  ^

tests\test_order_checkout_llm.py:162: AssertionError
_________________ TestCalculateShippingGenerated.test_tc_402 __________________

self = <test_order_checkout_llm.TestCalculateShippingGenerated object at 0x000001DC5456DB50>

    def test_tc_402(self):
        # Test domestic region with express and weight
        input_args = {'payable_amount': 50, 'total_weight': 10, 'region': 'domestic', 'express': True}
        expected_output = (22.0, False)
>       assert calculate_shipping(**input_args) == expected_output
E       assert (32.0, False) == (22.0, False)
E         At index 0 diff: 32.0 != 22.0
E         Full diff:
E         - (22.0, False)
E         ?  ^
E         + (32.0, False)
E         ?  ^

tests\test_order_checkout_llm.py:181: AssertionError
_________________ TestCalculateShippingGenerated.test_tc_403 __________________

self = <test_order_checkout_llm.TestCalculateShippingGenerated object at 0x000001DC5456DC70>

    def test_tc_403(self):
        # Test remote region with no express and weight
        input_args = {'payable_amount': 50, 'total_weight': 10, 'region': 'remote'}
        expected_output = (42.0, False)
>       assert calculate_shipping(**input_args) == expected_output
E       assert (30.0, False) == (42.0, False)
E         At index 0 diff: 30.0 != 42.0
E         Full diff:
E         - (42.0, False)
E         ?  ^^
E         + (30.0, False)
E         ?  ^^

tests\test_order_checkout_llm.py:187: AssertionError
___________________ TestCheckoutOrderGenerated.test_tc_502 ____________________

self = <test_order_checkout_llm.TestCheckoutOrderGenerated object at 0x000001DC5456E390>

    def test_tc_502(self):
        # Test high value order
        input_args = {'items': [{'sku': 'SKU1', 'qty': 10, 'unit_price': 50}], 'region': 'domestic', 'membership': 'gold', 'coupon': 'SAVE10', 'express': False, 'first_order': False}
        expected_output = {'lines': 1, 'subtotal': 500.0, 'discount': 75.0, 'payable': 425.0, 'shipping': 12.0, 'total': 437.0, 'total_weight': 0.0, 'free_shipping': False, 'discount_strategy': 'stackable', 'risk_tag': 'HIGH_VALUE'}
>       assert checkout_order(**input_args) == expected_output
E       AssertionError: assert {'discount': ...ines': 1, ...} == {'discount': ...ines': 1, ...}
E         Omitting 4 identical items, use -vv to show
E         Differing items:
E         {'free_shipping': True} != {'free_shipping': False}
E         {'discount': 60.0} != {'discount': 75.0}
E         {'risk_tag': 'NORMAL'} != {'risk_tag': 'HIGH_VALUE'}
E         {'total': 440.0} != {'total': 437.0}
E         {'payable': 440.0} != {'payable': 425.0}...
E
E         ...Full output truncated (32 lines hidden), use '-vv' to show

tests\test_order_checkout_llm.py:230: AssertionError
___________________ TestCheckoutOrderGenerated.test_tc_504 ____________________

self = <test_order_checkout_llm.TestCheckoutOrderGenerated object at 0x000001DC5456E5D0>

    def test_tc_504(self):
        # Test remote region with FREESHIP coupon
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 60}], 'region': 'remote', 'membership': 'none', 'coupon': 'FREESHIP', 'express': False, 'first_order': False}
        expected_output = {'lines': 1, 'subtotal': 60.0, 'discount': 0.0, 'payable': 60.0, 'shipping': 20.0, 'total': 80.0, 'total_weight': 0.0, 'free_shipping': False, 'discount_strategy': 'stackable', 'risk_tag': 'NORMAL'}
>       assert checkout_order(**input_args) == expected_output
E       AssertionError: assert {'discount': ...ines': 1, ...} == {'discount': ...ines': 1, ...}
E         Omitting 7 identical items, use -vv to show
E         Differing items:
E         {'total': 60.0} != {'total': 80.0}
E         {'free_shipping': True} != {'free_shipping': False}
E         {'shipping': 0.0} != {'shipping': 20.0}
E         Full diff:
E           {...
E
E         ...Full output truncated (19 lines hidden), use '-vv' to show

tests\test_order_checkout_llm.py:242: AssertionError
=========================== short test summary info ===========================
FAILED tests/test_order_checkout_llm.py::TestNormalizeItemsGenerated::test_tc_103
FAILED tests/test_order_checkout_llm.py::TestCalculateSubtotalGenerated::test_tc_202
FAILED tests/test_order_checkout_llm.py::TestCalculateDiscountGenerated::test_tc_308
FAILED tests/test_order_checkout_llm.py::TestCalculateDiscountGenerated::test_tc_309
FAILED tests/test_order_checkout_llm.py::TestCalculateShippingGenerated::test_tc_402
FAILED tests/test_order_checkout_llm.py::TestCalculateShippingGenerated::test_tc_403
FAILED tests/test_order_checkout_llm.py::TestCheckoutOrderGenerated::test_tc_502
FAILED tests/test_order_checkout_llm.py::TestCheckoutOrderGenerated::test_tc_504
======================== 8 failed, 32 passed in 0.41s =========================
```

---

## 4. 归档说明

| 说明项 | 内容 |
|---|---|
| 归档目的 | 固化 LLM V1 基线，便于后续做 Prompt 迭代、用例修订、质量对比 |
| 当前结论 | LLM 生成结果可被流水线解析并落地为 pytest；但存在预期值错误或规则理解偏差，导致 `8` 条失败 |
| 报告建议 | 在课程报告中将本文件作为“AI 生成初稿证据”，再附上“人工修订版测试集”与覆盖率改进对比 |

---

## 附录 A. LLM 输出全文（原文归档）

````markdown
```json
{
  "module": "whitebox_target.order_checkout",
  "functions": [
    {
      "name": "_round2",
      "analysis": {
        "total_statements": 1,
        "total_branches": 0,
        "control_flow_summary": "Single return statement with rounding adjustment."
      },
      "test_cases": [
        {
          "id": "TC_001",
          "description": "Test rounding with positive value",
          "input": {"value": 9.9999999},
          "expected_output": 10.0,
          "expected_exception": null
        },
        {
          "id": "TC_002",
          "description": "Test rounding with negative value",
          "input": {"value": -9.9999999},
          "expected_output": -10.0,
          "expected_exception": null
        },
        {
          "id": "TC_003",
          "description": "Test rounding with zero",
          "input": {"value": 0.0},
          "expected_output": 0.0,
          "expected_exception": null
        }
      ]
    },
    {
      "name": "normalize_items",
      "analysis": {
        "total_statements": 15,
        "total_branches": 12,
        "control_flow_summary": "Input validation with multiple branches for type checks, merging logic, and error handling."
      },
      "test_cases": [
        {
          "id": "TC_101",
          "description": "Test valid input with multiple items",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 10}, {"sku": "SKU1", "qty": 2, "unit_price": 10}]},
          "expected_output": [{"sku": "SKU1", "qty": 3, "unit_price": 10.0, "unit_weight": 0.0}],
          "expected_exception": null
        },
        {
          "id": "TC_102",
          "description": "Test invalid input with empty list",
          "input": {"items": []},
          "expected_output": null,
          "expected_exception": "ValueError: items must be a non-empty list"
        },
        {
          "id": "TC_103",
          "description": "Test invalid input with non-list type",
          "input": {"items": "not a list"},
          "expected_output": null,
          "expected_exception": "TypeError: items must be a non-empty list"
        },
        {
          "id": "TC_104",
          "description": "Test invalid item with non-dict type",
          "input": {"items": [123]},
          "expected_output": null,
          "expected_exception": "TypeError: each item must be a dict"
        },
        {
          "id": "TC_105",
          "description": "Test invalid sku with empty string",
          "input": {"items": [{"sku": "", "qty": 1, "unit_price": 10}]},
          "expected_output": null,
          "expected_exception": "ValueError: sku cannot be empty"
        },
        {
          "id": "TC_106",
          "description": "Test invalid qty with negative value",
          "input": {"items": [{"sku": "SKU1", "qty": -1, "unit_price": 10}]},
          "expected_output": null,
          "expected_exception": "ValueError: qty must be within 1..99"
        },
        {
          "id": "TC_107",
          "description": "Test invalid unit_price with negative value",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": -10}]},
          "expected_output": null,
          "expected_exception": "ValueError: unit_price must be >= 0"
        },
        {
          "id": "TC_108",
          "description": "Test invalid unit_weight with negative value",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 10, "unit_weight": -1}]},
          "expected_output": null,
          "expected_exception": "ValueError: unit_weight must be >= 0"
        },
        {
          "id": "TC_109",
          "description": "Test merging with different unit prices",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 10}, {"sku": "SKU1", "qty": 1, "unit_price": 20}]},
          "expected_output": null,
          "expected_exception": "ValueError: same sku must keep identical unit_price"
        },
        {
          "id": "TC_110",
          "description": "Test merging with different unit weights",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 10, "unit_weight": 1}, {"sku": "SKU1", "qty": 1, "unit_price": 10, "unit_weight": 2}]},
          "expected_output": null,
          "expected_exception": "ValueError: same sku must keep identical unit_weight"
        },
        {
          "id": "TC_111",
          "description": "Test merging with exceeding max qty",
          "input": {"items": [{"sku": "SKU1", "qty": 50, "unit_price": 10}, {"sku": "SKU1", "qty": 50, "unit_price": 10}]},
          "expected_output": null,
          "expected_exception": "ValueError: merged qty exceeds 99"
        }
      ]
    },
    {
      "name": "calculate_subtotal",
      "analysis": {
        "total_statements": 7,
        "total_branches": 2,
        "control_flow_summary": "Normalization call, then simple summation with branch for empty list."
      },
      "test_cases": [
        {
          "id": "TC_201",
          "description": "Test valid input with multiple items",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 10}, {"sku": "SKU2", "qty": 2, "unit_price": 20}]},
          "expected_output": (50.0, 0.0, [{"sku": "SKU1", "qty": 1, "unit_price": 10.0, "unit_weight": 0.0}, {"sku": "SKU2", "qty": 2, "unit_price": 20.0, "unit_weight": 0.0}]),
          "expected_exception": null
        },
        {
          "id": "TC_202",
          "description": "Test empty list after normalization",
          "input": {"items": [{"sku": "SKU1", "qty": 0, "unit_price": 10}]},
          "expected_output": (0.0, 0.0, [{"sku": "SKU1", "qty": 0, "unit_price": 10.0, "unit_weight": 0.0}]),
          "expected_exception": null
        }
      ]
    },
    {
      "name": "calculate_discount",
      "analysis": {
        "total_statements": 15,
        "total_branches": 12,
        "control_flow_summary": "Multiple discount rules with branches for membership, coupon type, and stacking logic."
      },
      "test_cases": [
        {
          "id": "TC_301",
          "description": "Test membership discount with valid input",
          "input": {"subtotal": 100, "membership": "silver"},
          "expected_output": (5.0, "stackable"),
          "expected_exception": null
        },
        {
          "id": "TC_302",
          "description": "Test invalid membership type",
          "input": {"subtotal": 100, "membership": "platinum"},
          "expected_output": null,
          "expected_exception": "ValueError: invalid membership"
        },
        {
          "id": "TC_303",
          "description": "Test coupon discount with SAVE10",
          "input": {"subtotal": 150, "coupon": "SAVE10"},
          "expected_output": (10.0, "stackable"),
          "expected_exception": null
        },
        {
          "id": "TC_304",
          "description": "Test coupon discount with NEWUSER15",
          "input": {"subtotal": 60, "coupon": "NEWUSER15", "first_order": true},
          "expected_output": (9.0, "better_of_membership_or_newuser"),
          "expected_exception": null
        },
        {
          "id": "TC_305",
          "description": "Test coupon discount with HALF20",
          "input": {"subtotal": 250, "coupon": "HALF20"},
          "expected_output": (20.0, "stackable"),
          "expected_exception": null
        },
        {
          "id": "TC_306",
          "description": "Test coupon discount with FREESHIP",
          "input": {"subtotal": 60, "coupon": "FREESHIP"},
          "expected_output": (0.0, "stackable"),
          "expected_exception": null
        },
        {
          "id": "TC_307",
          "description": "Test invalid coupon type",
          "input": {"subtotal": 100, "coupon": "INVALID"},
          "expected_output": null,
          "expected_exception": "ValueError: unknown coupon"
        },
        {
          "id": "TC_308",
          "description": "Test discount stacking with membership and SAVE10",
          "input": {"subtotal": 150, "membership": "silver", "coupon": "SAVE10"},
          "expected_output": (15.0, "stackable"),
          "expected_exception": null
        },
        {
          "id": "TC_309",
          "description": "Test discount stacking with membership and NEWUSER15",
          "input": {"subtotal": 60, "membership": "silver", "coupon": "NEWUSER15", "first_order": true},
          "expected_output": (15.0, "better_of_membership_or_newuser"),
          "expected_exception": null
        },
        {
          "id": "TC_310",
          "description": "Test discount with invalid subtotal",
          "input": {"subtotal": -10, "membership": "silver"},
          "expected_output": null,
          "expected_exception": "ValueError: subtotal must be >= 0"
        }
      ]
    },
    {
      "name": "calculate_shipping",
      "analysis": {
        "total_statements": 12,
        "total_branches": 8,
        "control_flow_summary": "Shipping calculation with multiple branches for region, express, weight, and free shipping rules."
      },
      "test_cases": [
        {
          "id": "TC_401",
          "description": "Test local region with no express and no weight",
          "input": {"payable_amount": 50, "total_weight": 0, "region": "local"},
          "expected_output": (8.0, false),
          "expected_exception": null
        },
        {
          "id": "TC_402",
          "description": "Test domestic region with express and weight",
          "input": {"payable_amount": 50, "total_weight": 10, "region": "domestic", "express": true},
          "expected_output": (22.0, false),
          "expected_exception": null
        },
        {
          "id": "TC_403",
          "description": "Test remote region with no express and weight",
          "input": {"payable_amount": 50, "total_weight": 10, "region": "remote"},
          "expected_output": (42.0, false),
          "expected_exception": null
        },
        {
          "id": "TC_404",
          "description": "Test free shipping with local region and payable amount >= 88",
          "input": {"payable_amount": 90, "total_weight": 0, "region": "local"},
          "expected_output": (0.0, true),
          "expected_exception": null
        },
        {
          "id": "TC_405",
          "description": "Test free shipping with FREESHIP coupon",
          "input": {"payable_amount": 60, "total_weight": 0, "region": "domestic", "coupon": "FREESHIP"},
          "expected_output": (0.0, true),
          "expected_exception": null
        },
        {
          "id": "TC_406",
          "description": "Test invalid region type",
          "input": {"payable_amount": 50, "total_weight": 0, "region": "invalid"},
          "expected_output": null,
          "expected_exception": "ValueError: invalid region"
        },
        {
          "id": "TC_407",
          "description": "Test invalid payable amount",
          "input": {"payable_amount": -10, "total_weight": 0, "region": "local"},
          "expected_output": null,
          "expected_exception": "ValueError: payable_amount must be >= 0"
        },
        {
          "id": "TC_408",
          "description": "Test invalid total weight",
          "input": {"payable_amount": 50, "total_weight": -1, "region": "local"},
          "expected_output": null,
          "expected_exception": "ValueError: total_weight must be >= 0"
        }
      ]
    },
    {
      "name": "checkout_order",
      "analysis": {
        "total_statements": 18,
        "total_branches": 14,
        "control_flow_summary": "Combines all previous functions with multiple branches for discount strategy, free shipping, and risk tagging."
      },
      "test_cases": [
        {
          "id": "TC_501",
          "description": "Test full valid scenario",
          "input": {
            "items": [{"sku": "SKU1", "qty": 1, "unit_price": 50}, {"sku": "SKU2", "qty": 1, "unit_price": 50}],
            "region": "domestic",
            "membership": "gold",
            "coupon": "SAVE10",
            "express": true,
            "first_order": false
          },
          "expected_output": {
            "lines": 2,
            "subtotal": 100.0,
            "discount": 20.0,
            "payable": 80.0,
            "shipping": 22.0,
            "total": 102.0,
            "total_weight": 0.0,
            "free_shipping": false,
            "discount_strategy": "stackable",
            "risk_tag": "NORMAL"
          },
          "expected_exception": null
        },
        {
          "id": "TC_502",
          "description": "Test high value order",
          "input": {
            "items": [{"sku": "SKU1", "qty": 10, "unit_price": 50}],
            "region": "domestic",
            "membership": "gold",
            "coupon": "SAVE10",
            "express": false,
            "first_order": false
          },
          "expected_output": {
            "lines": 1,
            "subtotal": 500.0,
            "discount": 75.0,
            "payable": 425.0,
            "shipping": 12.0,
            "total": 437.0,
            "total_weight": 0.0,
            "free_shipping": false,
            "discount_strategy": "stackable",
            "risk_tag": "HIGH_VALUE"
          },
          "expected_exception": null
        },
        {
          "id": "TC_503",
          "description": "Test local region with first order and NEWUSER15 coupon",
          "input": {
            "items": [{"sku": "SKU1", "qty": 1, "unit_price": 60}],
            "region": "local",
            "membership": "none",
            "coupon": "NEWUSER15",
            "express": false,
            "first_order": true
          },
          "expected_output": {
            "lines": 1,
            "subtotal": 60.0,
            "discount": 9.0,
            "payable": 51.0,
            "shipping": 8.0,
            "total": 59.0,
            "total_weight": 0.0,
            "free_shipping": false,
            "discount_strategy": "better_of_membership_or_newuser",
            "risk_tag": "NORMAL"
          },
          "expected_exception": null
        },
        {
          "id": "TC_504",
          "description": "Test remote region with FREESHIP coupon",
          "input": {
            "items": [{"sku": "SKU1", "qty": 1, "unit_price": 60}],
            "region": "remote",
            "membership": "none",
            "coupon": "FREESHIP",
            "express": false,
            "first_order": false
          },
          "expected_output": {
            "lines": 1,
            "subtotal": 60.0,
            "discount": 0.0,
            "payable": 60.0,
            "shipping": 20.0,
            "total": 80.0,
            "total_weight": 0.0,
            "free_shipping": false,
            "discount_strategy": "stackable",
            "risk_tag": "NORMAL"
          },
          "expected_exception": null
        },
        {
          "id": "TC_505",
          "description": "Test invalid input with empty items",
          "input": {
            "items": [],
            "region": "domestic",
            "membership": "gold",
            "coupon": "SAVE10",
            "express": true,
            "first_order": false
          },
          "expected_output": null,
          "expected_exception": "ValueError: items must be a non-empty list"
        },
        {
          "id": "TC_506",
          "description": "Test invalid input with invalid region",
          "input": {
            "items": [{"sku": "SKU1", "qty": 1, "unit_price": 50}],
            "region": "invalid",
            "membership": "gold",
            "coupon": "SAVE10",
            "express": true,
            "first_order": false
          },
          "expected_output": null,
          "expected_exception": "ValueError: invalid region"
        }
      ]
    }
  ],
  "coverage_summary": {
    "statement_coverage_target": "100%",
    "branch_coverage_target": "100%"
  }
}
```
````
