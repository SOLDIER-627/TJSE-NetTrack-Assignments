# LLM V3 完整归档（双LLM流程）

## 1. 归档元信息

| 项目 | 内容 |
|---|---|
| 归档版本 | `LLM_V3_完整归档` |
| 归档日期 | `2026-04-16` |
| 目标模块 | `whitebox_target/order_checkout.py` |
| 流程模式 | `LLM-A plan-prompt -> LLM-B generate -> build-tests -> pytest` |
| 是否人工修订 | 否（保持原始生成结果） |
| 归档范围 | Planner输出、生成Prompt、LLM输出、pytest原始日志、基线记录 |

---

## 2. 归档文件清单

| 类型 | 文件路径 |
|---|---|
| Planner原始输出 | `llm_tool_materials/llm_plan_order_checkout_v1b.md` |
| 测试生成Prompt | `llm_tool_materials/generated_prompt_order_checkout_v3b.md` |
| LLM测试用例输出 | `llm_tool_materials/llm_output_order_checkout_v3b.md` |
| 自动生成测试脚本 | `tests/test_order_checkout_llm_v3b.py` |
| pytest原始日志 | `llm_tool_materials/pytest_order_checkout_v3b.log` |
| 基线记录 | `llm_tool_materials/LLM_V3_基线记录.md` |

---

## 3. Planner 原始输出（完整）

````markdown
```json
{
  "module": "whitebox_target.order_checkout",
  "planner_version": "v1",
  "focus_functions": [
    "normalize_items",
    "calculate_subtotal",
    "calculate_discount",
    "calculate_shipping",
    "checkout_order"
  ],
  "coverage_goals": {
    "statement": "100%",
    "branch": "100%",
    "condition": "critical paths",
    "path": "all",
    "du": "100%"
  },
  "input_contract": {
    "input_must_be_dict": true,
    "expected_exception_allowed": ["ValueError", "TypeError", "Exception"]
  },
  "global_constraints": [
    "All numeric inputs must be non-negative",
    "Discounts cannot exceed subtotal",
    "Final total must be non-negative"
  ],
  "function_plans": [
    {
      "name": "normalize_items",
      "key_branches": [
        "Valid non-empty list with valid items",
        "Empty list input",
        "Invalid list type input",
        "Item with invalid sku type",
        "Item with empty sku",
        "Item with invalid qty type",
        "Item with invalid unit_price type",
        "Item with invalid unit_weight type",
        "Item with negative values",
        "Item with merged quantities exceeding MAX_QTY_PER_LINE"
      ],
      "boundary_values": [
        "List with single item at boundary of MAX_QTY_PER_LINE",
        "List with multiple items at boundary of 1/99 for qty",
        "List with negative/zero unit_price or unit_weight",
        "List with non-numeric unit_price or unit_weight"
      ],
      "error_cases": [
        "Empty list input",
        "List with non-dict items",
        "Item with missing required keys",
        "Item with duplicate skus with different prices/weights"
      ],
      "min_cases": 6
    },
    {
      "name": "calculate_subtotal",
      "key_branches": [
        "Valid non-empty items list",
        "Empty items list (should raise ValueError)",
        "Items with zero subtotal",
        "Items with maximum allowed qty",
        "Items with maximum allowed unit_price",
        "Items with maximum allowed unit_weight"
      ],
      "boundary_values": [
        "Items with subtotal just below and above 88 for free shipping",
        "Items with total_weight just below and above 5kg for extra shipping"
      ],
      "error_cases": [
        "Items with invalid types for keys",
        "Items with negative subtotal or weight",
        "Items with non-numeric values"
      ],
      "min_cases": 5
    },
    {
      "name": "calculate_discount",
      "key_branches": [
        "No discount applied",
        "Membership discount applied",
        "Coupon discount applied",
        "NEWUSER15 with first_order",
        "NEWUSER15 without first_order",
        "HALF20 with subtotal below 200",
        "HALF20 with subtotal above 200",
        "Coupon with invalid code",
        "Discount stacking",
        "Discount capped at subtotal"
      ],
      "boundary_values": [
        "Subtotal exactly at 100 for SAVE10",
        "Subtotal just below and above 50 for NEWUSER15",
        "Subtotal just below and above 200 for HALF20"
      ],
      "error_cases": [
        "Subtotal below 0",
        "Invalid membership code",
        "Invalid coupon code",
        "NEWUSER15 with non-first_order and subtotal below 50"
      ],
      "min_cases": 6
    },
    {
      "name": "calculate_shipping",
      "key_branches": [
        "Local region without express",
        "Domestic region without express",
        "Remote region without express",
        "Local region with express",
        "Domestic region with express",
        "Remote region with express",
        "Free shipping conditions met",
        "Extra weight charge applied",
        "Invalid region code",
        "Invalid express boolean"
      ],
      "boundary_values": [
        "Total_weight exactly at 5kg",
        "Total_weight just below and above 5kg",
        "Payable amount exactly at 88 for free shipping",
        "Payable amount just below and above 88"
      ],
      "error_cases": [
        "Payable amount below 0",
        "Total_weight below 0",
        "Invalid region code",
        "Invalid express boolean"
      ],
      "min_cases": 6
    },
    {
      "name": "checkout_order",
      "key_branches": [
        "Valid inputs with no exceptions",
        "Invalid items list causing exception",
        "Invalid region causing exception",
        "Invalid membership causing exception",
        "Invalid coupon causing exception",
        "Express with valid inputs",
        "First_order with valid inputs",
        "Free shipping conditions met",
        "High value risk tag",
        "Normal value risk tag"
      ],
      "boundary_values": [
        "Total just below and above 500 for risk tag",
        "Payable amount exactly at 88 for free shipping",
        "Payable amount just below and above 50 for NEWUSER15"
      ],
      "error_cases": [
        "Invalid input types for any parameter",
        "Invalid combinations of inputs causing exceptions",
        "Free shipping not applied when conditions met"
      ],
      "min_cases": 7
    }
  ],
  "quality_gates": [
    "All branches in critical functions must be covered",
    "Boundary value cases must pass",
    "Error cases must raise appropriate exceptions",
    "Final output must match expected format"
  ]
}
```
````

---

## 4. 生成 Prompt（完整）

````markdownYou are a professional white-box testing assistant.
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


        ==================== PLANNER OUTPUT (MUST FOLLOW) ====================
        Use the planner output below as hard constraints for generating tests.
        - Keep JSON output parseable.
        - Ensure each test case field "input" is a dict of function kwargs.
        - expected_exception should be null or one of: "ValueError", "TypeError", "Exception".
        - Do not output non-JSON commentary.
        - Keep output concise to avoid truncation.
        - Total generated test cases must be <= 30.
        - For each function, generate around min_cases in planner output (not much more).
        - Keep analysis fields short (one sentence each).
        - If token budget is tight, reduce case count but keep valid and complete JSON.

        ```json
        {
  "module": "whitebox_target.order_checkout",
  "planner_version": "v1",
  "focus_functions": [
    "normalize_items",
    "calculate_subtotal",
    "calculate_discount",
    "calculate_shipping",
    "checkout_order"
  ],
  "coverage_goals": {
    "statement": "100%",
    "branch": "100%",
    "condition": "critical paths",
    "path": "all",
    "du": "100%"
  },
  "input_contract": {
    "input_must_be_dict": true,
    "expected_exception_allowed": [
      "ValueError",
      "TypeError",
      "Exception"
    ]
  },
  "global_constraints": [
    "All numeric inputs must be non-negative",
    "Discounts cannot exceed subtotal",
    "Final total must be non-negative"
  ],
  "function_plans": [
    {
      "name": "normalize_items",
      "key_branches": [
        "Valid non-empty list with valid items",
        "Empty list input",
        "Invalid list type input",
        "Item with invalid sku type",
        "Item with empty sku",
        "Item with invalid qty type",
        "Item with invalid unit_price type",
        "Item with invalid unit_weight type",
        "Item with negative values",
        "Item with merged quantities exceeding MAX_QTY_PER_LINE"
      ],
      "boundary_values": [
        "List with single item at boundary of MAX_QTY_PER_LINE",
        "List with multiple items at boundary of 1/99 for qty",
        "List with negative/zero unit_price or unit_weight",
        "List with non-numeric unit_price or unit_weight"
      ],
      "error_cases": [
        "Empty list input",
        "List with non-dict items",
        "Item with missing required keys",
        "Item with duplicate skus with different prices/weights"
      ],
      "min_cases": 6
    },
    {
      "name": "calculate_subtotal",
      "key_branches": [
        "Valid non-empty items list",
        "Empty items list (should raise ValueError)",
        "Items with zero subtotal",
        "Items with maximum allowed qty",
        "Items with maximum allowed unit_price",
        "Items with maximum allowed unit_weight"
      ],
      "boundary_values": [
        "Items with subtotal just below and above 88 for free shipping",
        "Items with total_weight just below and above 5kg for extra shipping"
      ],
      "error_cases": [
        "Items with invalid types for keys",
        "Items with negative subtotal or weight",
        "Items with non-numeric values"
      ],
      "min_cases": 5
    },
    {
      "name": "calculate_discount",
      "key_branches": [
        "No discount applied",
        "Membership discount applied",
        "Coupon discount applied",
        "NEWUSER15 with first_order",
        "NEWUSER15 without first_order",
        "HALF20 with subtotal below 200",
        "HALF20 with subtotal above 200",
        "Coupon with invalid code",
        "Discount stacking",
        "Discount capped at subtotal"
      ],
      "boundary_values": [
        "Subtotal exactly at 100 for SAVE10",
        "Subtotal just below and above 50 for NEWUSER15",
        "Subtotal just below and above 200 for HALF20"
      ],
      "error_cases": [
        "Subtotal below 0",
        "Invalid membership code",
        "Invalid coupon code",
        "NEWUSER15 with non-first_order and subtotal below 50"
      ],
      "min_cases": 6
    },
    {
      "name": "calculate_shipping",
      "key_branches": [
        "Local region without express",
        "Domestic region without express",
        "Remote region without express",
        "Local region with express",
        "Domestic region with express",
        "Remote region with express",
        "Free shipping conditions met",
        "Extra weight charge applied",
        "Invalid region code",
        "Invalid express boolean"
      ],
      "boundary_values": [
        "Total_weight exactly at 5kg",
        "Total_weight just below and above 5kg",
        "Payable amount exactly at 88 for free shipping",
        "Payable amount just below and above 88"
      ],
      "error_cases": [
        "Payable amount below 0",
        "Total_weight below 0",
        "Invalid region code",
        "Invalid express boolean"
      ],
      "min_cases": 6
    },
    {
      "name": "checkout_order",
      "key_branches": [
        "Valid inputs with no exceptions",
        "Invalid items list causing exception",
        "Invalid region causing exception",
        "Invalid membership causing exception",
        "Invalid coupon causing exception",
        "Express with valid inputs",
        "First_order with valid inputs",
        "Free shipping conditions met",
        "High value risk tag",
        "Normal value risk tag"
      ],
      "boundary_values": [
        "Total just below and above 500 for risk tag",
        "Payable amount exactly at 88 for free shipping",
        "Payable amount just below and above 50 for NEWUSER15"
      ],
      "error_cases": [
        "Invalid input types for any parameter",
        "Invalid combinations of inputs causing exceptions",
        "Free shipping not applied when conditions met"
      ],
      "min_cases": 7
    }
  ],
  "quality_gates": [
    "All branches in critical functions must be covered",
    "Boundary value cases must pass",
    "Error cases must raise appropriate exceptions",
    "Final output must match expected format"
  ]
}
        ```

````

---

## 5. LLM 输出（完整）

````markdown
```json
{
  "module": "whitebox_target.order_checkout",
  "functions": [
    {
      "name": "normalize_items",
      "analysis": {
        "total_statements": 18,
        "total_branches": 10,
        "control_flow_summary": "Input validation and merging of items based on SKU."
      },
      "test_cases": [
        {
          "id": "TC_001",
          "description": "Valid non-empty list with valid items",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 10, "unit_weight": 1.0}]},
          "expected_output": [{"sku": "SKU1", "qty": 1, "unit_price": 10.0, "unit_weight": 1.0}],
          "expected_exception": null
        },
        {
          "id": "TC_002",
          "description": "Empty list input",
          "input": {"items": []},
          "expected_output": [],
          "expected_exception": "ValueError"
        },
        {
          "id": "TC_003",
          "description": "Invalid list type input",
          "input": {"items": "not a list"},
          "expected_output": null,
          "expected_exception": "TypeError"
        },
        {
          "id": "TC_004",
          "description": "Item with invalid sku type",
          "input": {"items": [{"sku": 123, "qty": 1, "unit_price": 10, "unit_weight": 1.0}]},
          "expected_output": null,
          "expected_exception": "TypeError"
        },
        {
          "id": "TC_005",
          "description": "Item with empty sku",
          "input": {"items": [{"sku": " ", "qty": 1, "unit_price": 10, "unit_weight": 1.0}]},
          "expected_output": null,
          "expected_exception": "ValueError"
        },
        {
          "id": "TC_006",
          "description": "Item with invalid qty type",
          "input": {"items": [{"sku": "SKU1", "qty": "1", "unit_price": 10, "unit_weight": 1.0}]},
          "expected_output": null,
          "expected_exception": "TypeError"
        },
        {
          "id": "TC_007",
          "description": "Item with invalid unit_price type",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": "10", "unit_weight": 1.0}]},
          "expected_output": null,
          "expected_exception": "TypeError"
        },
        {
          "id": "TC_008",
          "description": "Item with invalid unit_weight type",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 10, "unit_weight": "1.0"}]},
          "expected_output": null,
          "expected_exception": "TypeError"
        },
        {
          "id": "TC_009",
          "description": "Item with negative values",
          "input": {"items": [{"sku": "SKU1", "qty": -1, "unit_price": -10, "unit_weight": -1.0}]},
          "expected_output": null,
          "expected_exception": "ValueError"
        },
        {
          "id": "TC_010",
          "description": "Item with merged quantities exceeding MAX_QTY_PER_LINE",
          "input": {"items": [{"sku": "SKU1", "qty": 99, "unit_price": 10, "unit_weight": 1.0}, {"sku": "SKU1", "qty": 1, "unit_price": 10, "unit_weight": 1.0}]},
          "expected_output": [{"sku": "SKU1", "qty": 100, "unit_price": 10.0, "unit_weight": 1.0}],
          "expected_exception": null
        }
      ]
    },
    {
      "name": "calculate_subtotal",
      "analysis": {
        "total_statements": 8,
        "total_branches": 5,
        "control_flow_summary": "Calculate subtotal and total weight from normalized items."
      },
      "test_cases": [
        {
          "id": "TC_011",
          "description": "Valid non-empty items list",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 10, "unit_weight": 1.0}]},
          "expected_output": (10.0, 1.0, [{"sku": "SKU1", "qty": 1, "unit_price": 10.0, "unit_weight": 1.0}]),
          "expected_exception": null
        },
        {
          "id": "TC_012",
          "description": "Empty items list (should raise ValueError)",
          "input": {"items": []},
          "expected_output": null,
          "expected_exception": "ValueError"
        },
        {
          "id": "TC_013",
          "description": "Items with zero subtotal",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 0, "unit_weight": 1.0}]},
          "expected_output": (0.0, 1.0, [{"sku": "SKU1", "qty": 1, "unit_price": 0.0, "unit_weight": 1.0}]),
          "expected_exception": null
        },
        {
          "id": "TC_014",
          "description": "Items with maximum allowed qty",
          "input": {"items": [{"sku": "SKU1", "qty": 99, "unit_price": 10, "unit_weight": 1.0}]},
          "expected_output": (990.0, 99.0, [{"sku": "SKU1", "qty": 99, "unit_price": 10.0, "unit_weight": 1.0}]),
          "expected_exception": null
        },
        {
          "id": "TC_015",
          "description": "Items with maximum allowed unit_price",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 999999, "unit_weight": 1.0}]},
          "expected_output": (999999.0, 1.0, [{"sku": "SKU1", "qty": 1, "unit_price": 999999.0, "unit_weight": 1.0}]),
          "expected_exception": null
        }
      ]
    },
    {
      "name": "calculate_discount",
      "analysis": {
        "total_statements": 15,
        "total_branches": 9,
        "control_flow_summary": "Calculate discount based on membership and coupon."
      },
      "test_cases": [
        {
          "id": "TC_016",
          "description": "No discount applied",
          "input": {"subtotal": 50, "membership": "none", "coupon": None},
          "expected_output": (0.0, "stackable"),
          "expected_exception": null
        },
        {
          "id": "TC_017",
          "description": "Membership discount applied",
          "input": {"subtotal": 50, "membership": "silver", "coupon": None},
          "expected_output": (2.5, "stackable"),
          "expected_exception": null
        },
        {
          "id": "TC_018",
          "description": "Coupon discount applied",
          "input": {"subtotal": 50, "membership": "none", "coupon": "SAVE10"},
          "expected_output": (10.0, "stackable"),
          "expected_exception": null
        },
        {
          "id": "TC_019",
          "description": "NEWUSER15 with first_order",
          "input": {"subtotal": 50, "membership": "none", "coupon": "NEWUSER15", "first_order": true},
          "expected_output": (7.5, "better_of_membership_or_newuser"),
          "expected_exception": null
        },
        {
          "id": "TC_020",
          "description": "NEWUSER15 without first_order",
          "input": {"subtotal": 50, "membership": "none", "coupon": "NEWUSER15", "first_order": false},
          "expected_output": (0.0, "stackable"),
          "expected_exception": null
        },
        {
          "id": "TC_021",
          "description": "HALF20 with subtotal below 200",
          "input": {"subtotal": 199, "membership": "none", "coupon": "HALF20"},
          "expected_output": (0.0, "stackable"),
          "expected_exception": null
        },
        {
          "id": "TC_022",
          "description": "HALF20 with subtotal above 200",
          "input": {"subtotal": 200, "membership": "none", "coupon": "HALF20"},
          "expected_output": (20.0, "stackable"),
          "expected_exception": null
        },
        {
          "id": "TC_023",
          "description": "Coupon with invalid code",
          "input": {"subtotal": 50, "membership": "none", "coupon": "INVALID"},
          "expected_output": null,
          "expected_exception": "ValueError"
        },
        {
          "id": "TC_024",
          "description": "Discount stacking",
          "input": {"subtotal": 100, "membership": "silver", "coupon": "SAVE10"},
          "expected_output": (12.5, "stackable"),
          "expected_exception": null
        }
      ]
    },
    {
      "name": "calculate_shipping",
      "analysis": {
        "total_statements": 12,
        "total_branches": 9,
        "control_flow_summary": "Calculate shipping cost based on region, express, and weight."
      },
      "test_cases": [
        {
          "id": "TC_025",
          "description": "Local region without express",
          "input": {"payable_amount": 50, "total_weight": 5.0, "region": "local"},
          "expected_output": (8.0, false),
          "expected_exception": null
        },
        {
          "id": "TC_026",
          "description": "Domestic region without express",
          "input": {"payable_amount": 50, "total_weight": 5.0, "region": "domestic"},
          "expected_output": (12.0, false),
          "expected_exception": null
        },
        {
          "id": "TC_027",
          "description": "Remote region without express",
          "input": {"payable_amount": 50, "total_weight": 5.0, "region": "remote"},
          "expected_output": (20.0, false),
          "expected_exception": null
        },
        {
          "id": "TC_028",
          "description": "Local region with express",
          "input": {"payable_amount": 50, "total_weight": 5.0, "region": "local", "express": true},
          "expected_output": (18.0, false),
          "expected_exception": null
        },
        {
          "id": "TC_029",
          "description": "Domestic region with express",
          "input": {"payable_amount": 50, "total_weight": 5.0, "region": "domestic", "express": true},
          "expected_output": (22.0, false),
          "expected_exception": null
        },
        {
          "id": "TC_030",
          "description": "Remote region with express",
          "input": {"payable_amount": 50, "total_weight": 5.0, "region": "remote", "express": true},
          "expected_output": (30.0, false),
          "expected_exception": null
        },
        {
          "id": "TC_031",
          "description": "Free shipping conditions met",
          "input": {"payable_amount": 88, "total_weight": 5.0, "region": "local", "coupon": "FREESHIP"},
          "expected_output": (0.0, true),
          "expected_exception": null
        },
        {
          "id": "TC_032",
          "description": "Extra weight charge applied",
          "input": {"payable_amount": 50, "total_weight": 6.0, "region": "local"},
          "expected_output": (10.0, false),
          "expected_exception": null
        },
        {
          "id": "TC_033",
          "description": "Invalid region code",
          "input": {"payable_amount": 50, "total_weight": 5.0, "region": "invalid"},
          "expected_output": null,
          "expected_exception": "ValueError"
        }
      ]
    },
    {
      "name": "checkout_order",
      "analysis": {
        "total_statements": 22,
        "total_branches": 10,
        "control_flow_summary": "Calculate final order total including discount and shipping."
      },
      "test_cases": [
        {
          "id": "TC_034",
          "description": "Valid inputs with no exceptions",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 10, "unit_weight": 1.0}], "region": "local", "membership": "silver", "coupon": "SAVE10"},
          "expected_output": {"lines": 1, "subtotal": 10.0, "discount": 2.5, "payable": 7.5, "shipping": 8.0, "total": 15.5, "total_weight": 1.0, "free_shipping": false, "discount_strategy": "stackable", "risk_tag": "NORMAL"},
          "expected_exception": null
        },
        {
          "id": "TC_035",
          "description": "Invalid items list causing exception",
          "input": {"items": "not a list", "region": "local"},
          "expected_output": null,
          "expected_exception": "TypeError"
        },
        {
          "id": "TC_036",
          "description": "Invalid region causing exception",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 10, "unit_weight": 1.0}], "region": "invalid"},
          "expected_output": null,
          "expected_exception": "ValueError"
        },
        {
          "id": "TC_037",
          "description": "Invalid membership causing exception",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 10, "unit_weight": 1.0}], "region": "local", "membership": "invalid"},
          "expected_output": null,
          "expected_exception": "ValueError"
        },
        {
          "id": "TC_038",
          "description": "Invalid coupon causing exception",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 10, "unit_weight": 1.0}], "region": "local", "membership": "silver", "coupon": "INVALID"},
          "expected_output": null,
          "expected_exception": "ValueError"
        },
        {
          "id": "TC_039",
          "description": "Express with valid inputs",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 10, "unit_weight": 1.0}], "region": "local", "membership": "silver", "coupon": "SAVE10", "express": true},
          "expected_output": {"lines": 1, "subtotal": 10.0, "discount": 2.5, "payable": 7.5, "shipping": 18.0, "total": 25.5, "total_weight": 1.0, "free_shipping": false, "discount_strategy": "stackable", "risk_tag": "NORMAL"},
          "expected_exception": null
        },
        {
          "id": "TC_040",
          "description": "First_order with valid inputs",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 10, "unit_weight": 1.0}], "region": "local", "membership": "silver", "coupon": "NEWUSER15", "first_order": true},
          "expected_output": {"lines": 1, "subtotal": 10.0, "discount": 7.5, "payable": 2.5, "shipping": 8.0, "total": 10.5, "total_weight": 1.0, "free_shipping": false, "discount_strategy": "better_of_membership_or_newuser", "risk_tag": "NORMAL"},
          "expected_exception": null
        },
        {
          "id": "TC_041",
          "description": "Free shipping conditions met",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 10, "unit_weight": 1.0}], "region": "local", "membership": "silver", "coupon": "FREESHIP", "first_order": false},
          "expected_output": {"lines": 1, "subtotal": 10.0, "discount": 0.0, "payable": 10.0, "shipping": 0.0, "total": 10.0, "total_weight": 1.0, "free_shipping": true, "discount_strategy": "stackable", "risk_tag": "NORMAL"},
          "expected_exception": null
        },
        {
          "id": "TC_042",
          "description": "High value risk tag",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 500, "unit_weight": 1.0}], "region": "local", "membership": "silver", "coupon": "SAVE10"},
          "expected_output": {"lines": 1, "subtotal": 500.0, "discount": 25.0, "payable": 475.0, "shipping": 8.0, "total": 483.0, "total_weight": 1.0, "free_shipping": false, "discount_strategy": "stackable", "risk_tag": "HIGH_VALUE"},
          "expected_exception": null
        },
        {
          "id": "TC_043",
          "description": "Normal value risk tag",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 499, "unit_weight": 1.0}], "region": "local", "membership": "silver", "coupon": "SAVE10"},
          "expected_output": {"lines": 1, "subtotal": 499.0, "discount": 24.95, "payable": 474.05, "shipping": 8.0, "total": 482.05, "total_weight": 1.0, "free_shipping": false, "discount_strategy": "stackable", "risk_tag": "NORMAL"},
          "expected_exception": null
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

---

## 6. pytest 原始日志（完整）

````text============================= test session starts =============================
platform win32 -- Python 3.12.7, pytest-7.4.0, pluggy-1.0.0 -- D:\machineLearning\anaconda3\python.exe
cachedir: .pytest_cache
rootdir: E:\Homework\SoftwareTest\Assignment1\soft-test-assignment1
plugins: cov-4.1.0
collecting ... collected 43 items

tests/test_order_checkout_llm_v3b.py::TestNormalizeItemsGenerated::test_tc_001 PASSED [  2%]
tests/test_order_checkout_llm_v3b.py::TestNormalizeItemsGenerated::test_tc_002 PASSED [  4%]
tests/test_order_checkout_llm_v3b.py::TestNormalizeItemsGenerated::test_tc_003 FAILED [  6%]
tests/test_order_checkout_llm_v3b.py::TestNormalizeItemsGenerated::test_tc_004 PASSED [  9%]
tests/test_order_checkout_llm_v3b.py::TestNormalizeItemsGenerated::test_tc_005 PASSED [ 11%]
tests/test_order_checkout_llm_v3b.py::TestNormalizeItemsGenerated::test_tc_006 PASSED [ 13%]
tests/test_order_checkout_llm_v3b.py::TestNormalizeItemsGenerated::test_tc_007 PASSED [ 16%]
tests/test_order_checkout_llm_v3b.py::TestNormalizeItemsGenerated::test_tc_008 PASSED [ 18%]
tests/test_order_checkout_llm_v3b.py::TestNormalizeItemsGenerated::test_tc_009 PASSED [ 20%]
tests/test_order_checkout_llm_v3b.py::TestNormalizeItemsGenerated::test_tc_010 FAILED [ 23%]
tests/test_order_checkout_llm_v3b.py::TestCalculateSubtotalGenerated::test_tc_011 PASSED [ 25%]
tests/test_order_checkout_llm_v3b.py::TestCalculateSubtotalGenerated::test_tc_012 PASSED [ 27%]
tests/test_order_checkout_llm_v3b.py::TestCalculateSubtotalGenerated::test_tc_013 PASSED [ 30%]
tests/test_order_checkout_llm_v3b.py::TestCalculateSubtotalGenerated::test_tc_014 PASSED [ 32%]
tests/test_order_checkout_llm_v3b.py::TestCalculateSubtotalGenerated::test_tc_015 PASSED [ 34%]
tests/test_order_checkout_llm_v3b.py::TestCalculateDiscountGenerated::test_tc_016 PASSED [ 37%]
tests/test_order_checkout_llm_v3b.py::TestCalculateDiscountGenerated::test_tc_017 PASSED [ 39%]
tests/test_order_checkout_llm_v3b.py::TestCalculateDiscountGenerated::test_tc_018 FAILED [ 41%]
tests/test_order_checkout_llm_v3b.py::TestCalculateDiscountGenerated::test_tc_019 PASSED [ 44%]
tests/test_order_checkout_llm_v3b.py::TestCalculateDiscountGenerated::test_tc_020 FAILED [ 46%]
tests/test_order_checkout_llm_v3b.py::TestCalculateDiscountGenerated::test_tc_021 PASSED [ 48%]
tests/test_order_checkout_llm_v3b.py::TestCalculateDiscountGenerated::test_tc_022 PASSED [ 51%]
tests/test_order_checkout_llm_v3b.py::TestCalculateDiscountGenerated::test_tc_023 PASSED [ 53%]
tests/test_order_checkout_llm_v3b.py::TestCalculateDiscountGenerated::test_tc_024 FAILED [ 55%]
tests/test_order_checkout_llm_v3b.py::TestCalculateShippingGenerated::test_tc_025 PASSED [ 58%]
tests/test_order_checkout_llm_v3b.py::TestCalculateShippingGenerated::test_tc_026 PASSED [ 60%]
tests/test_order_checkout_llm_v3b.py::TestCalculateShippingGenerated::test_tc_027 PASSED [ 62%]
tests/test_order_checkout_llm_v3b.py::TestCalculateShippingGenerated::test_tc_028 PASSED [ 65%]
tests/test_order_checkout_llm_v3b.py::TestCalculateShippingGenerated::test_tc_029 PASSED [ 67%]
tests/test_order_checkout_llm_v3b.py::TestCalculateShippingGenerated::test_tc_030 PASSED [ 69%]
tests/test_order_checkout_llm_v3b.py::TestCalculateShippingGenerated::test_tc_031 PASSED [ 72%]
tests/test_order_checkout_llm_v3b.py::TestCalculateShippingGenerated::test_tc_032 PASSED [ 74%]
tests/test_order_checkout_llm_v3b.py::TestCalculateShippingGenerated::test_tc_033 PASSED [ 76%]
tests/test_order_checkout_llm_v3b.py::TestCheckoutOrderGenerated::test_tc_034 FAILED [ 79%]
tests/test_order_checkout_llm_v3b.py::TestCheckoutOrderGenerated::test_tc_035 FAILED [ 81%]
tests/test_order_checkout_llm_v3b.py::TestCheckoutOrderGenerated::test_tc_036 PASSED [ 83%]
tests/test_order_checkout_llm_v3b.py::TestCheckoutOrderGenerated::test_tc_037 PASSED [ 86%]
tests/test_order_checkout_llm_v3b.py::TestCheckoutOrderGenerated::test_tc_038 PASSED [ 88%]
tests/test_order_checkout_llm_v3b.py::TestCheckoutOrderGenerated::test_tc_039 FAILED [ 90%]
tests/test_order_checkout_llm_v3b.py::TestCheckoutOrderGenerated::test_tc_040 FAILED [ 93%]
tests/test_order_checkout_llm_v3b.py::TestCheckoutOrderGenerated::test_tc_041 FAILED [ 95%]
tests/test_order_checkout_llm_v3b.py::TestCheckoutOrderGenerated::test_tc_042 FAILED [ 97%]
tests/test_order_checkout_llm_v3b.py::TestCheckoutOrderGenerated::test_tc_043 FAILED [100%]

================================== FAILURES ===================================
___________________ TestNormalizeItemsGenerated.test_tc_003 ___________________

self = <test_order_checkout_llm_v3b.TestNormalizeItemsGenerated object at 0x00000225DC55C170>

    def test_tc_003(self):
        # Invalid list type input
        input_args = {'items': 'not a list'}
        with pytest.raises(TypeError):
>           normalize_items(**input_args)

tests\test_order_checkout_llm_v3b.py:27: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

items = 'not a list'

    def normalize_items(items: list[dict]) -> list[dict]:
        if not isinstance(items, list) or not items:
>           raise ValueError("items must be a non-empty list")
E           ValueError: items must be a non-empty list

whitebox_target\order_checkout.py:36: ValueError
___________________ TestNormalizeItemsGenerated.test_tc_010 ___________________

self = <test_order_checkout_llm_v3b.TestNormalizeItemsGenerated object at 0x00000225DC55C950>

    def test_tc_010(self):
        # Item with merged quantities exceeding MAX_QTY_PER_LINE
        input_args = {'items': [{'sku': 'SKU1', 'qty': 99, 'unit_price': 10, 'unit_weight': 1.0}, {'sku': 'SKU1', 'qty': 1, 'unit_price': 10, 'unit_weight': 1.0}]}
        expected_output = [{'sku': 'SKU1', 'qty': 100, 'unit_price': 10.0, 'unit_weight': 1.0}]
>       assert normalize_items(**input_args) == expected_output

tests\test_order_checkout_llm_v3b.py:69: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

items = [{'qty': 99, 'sku': 'SKU1', 'unit_price': 10, 'unit_weight': 1.0}, {'qty': 1, 'sku': 'SKU1', 'unit_price': 10, 'unit_weight': 1.0}]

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
>               raise ValueError("merged qty exceeds 99")
E               ValueError: merged qty exceeds 99

whitebox_target\order_checkout.py:86: ValueError
_________________ TestCalculateDiscountGenerated.test_tc_018 __________________

self = <test_order_checkout_llm_v3b.TestCalculateDiscountGenerated object at 0x00000225DC55C6B0>

    def test_tc_018(self):
        # Coupon discount applied
        input_args = {'subtotal': 50, 'membership': 'none', 'coupon': 'SAVE10'}
        expected_output = (10.0, 'stackable')
>       assert calculate_discount(**input_args) == expected_output
E       AssertionError: assert (0.0, 'stackable') == (10.0, 'stackable')
E         At index 0 diff: 0.0 != 10.0
E         Full diff:
E         - (10.0, 'stackable')
E         ?  -
E         + (0.0, 'stackable')

tests\test_order_checkout_llm_v3b.py:119: AssertionError
_________________ TestCalculateDiscountGenerated.test_tc_020 __________________

self = <test_order_checkout_llm_v3b.TestCalculateDiscountGenerated object at 0x00000225DC55CEF0>

    def test_tc_020(self):
        # NEWUSER15 without first_order
        input_args = {'subtotal': 50, 'membership': 'none', 'coupon': 'NEWUSER15', 'first_order': False}
        expected_output = (0.0, 'stackable')
>       assert calculate_discount(**input_args) == expected_output
E       AssertionError: assert (0.0, 'better...p_or_newuser') == (0.0, 'stackable')
E         At index 1 diff: 'better_of_membership_or_newuser' != 'stackable'
E         Full diff:
E         - (0.0, 'stackable')
E         + (0.0, 'better_of_membership_or_newuser')

tests\test_order_checkout_llm_v3b.py:131: AssertionError
_________________ TestCalculateDiscountGenerated.test_tc_024 __________________

self = <test_order_checkout_llm_v3b.TestCalculateDiscountGenerated object at 0x00000225DC55D370>

    def test_tc_024(self):
        # Discount stacking
        input_args = {'subtotal': 100, 'membership': 'silver', 'coupon': 'SAVE10'}
        expected_output = (12.5, 'stackable')
>       assert calculate_discount(**input_args) == expected_output
E       AssertionError: assert (15.0, 'stackable') == (12.5, 'stackable')
E         At index 0 diff: 15.0 != 12.5
E         Full diff:
E         - (12.5, 'stackable')
E         ?   ^ ^
E         + (15.0, 'stackable')
E         ?   ^ ^

tests\test_order_checkout_llm_v3b.py:155: AssertionError
___________________ TestCheckoutOrderGenerated.test_tc_034 ____________________

self = <test_order_checkout_llm_v3b.TestCheckoutOrderGenerated object at 0x00000225DC55DC70>

    def test_tc_034(self):
        # Valid inputs with no exceptions
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 10, 'unit_weight': 1.0}], 'region': 'local', 'membership': 'silver', 'coupon': 'SAVE10'}
        expected_output = {'lines': 1, 'subtotal': 10.0, 'discount': 2.5, 'payable': 7.5, 'shipping': 8.0, 'total': 15.5, 'total_weight': 1.0, 'free_shipping': False, 'discount_strategy': 'stackable', 'risk_tag': 'NORMAL'}
>       assert checkout_order(**input_args) == expected_output
E       AssertionError: assert {'discount': ...ines': 1, ...} == {'discount': ...ines': 1, ...}
E         Omitting 7 identical items, use -vv to show
E         Differing items:
E         {'total': 17.5} != {'total': 15.5}
E         {'discount': 0.5} != {'discount': 2.5}
E         {'payable': 9.5} != {'payable': 7.5}
E         Full diff:
E           {...
E         
E         ...Full output truncated (20 lines hidden), use '-vv' to show

tests\test_order_checkout_llm_v3b.py:217: AssertionError
___________________ TestCheckoutOrderGenerated.test_tc_035 ____________________

self = <test_order_checkout_llm_v3b.TestCheckoutOrderGenerated object at 0x00000225DA06A810>

    def test_tc_035(self):
        # Invalid items list causing exception
        input_args = {'items': 'not a list', 'region': 'local'}
        with pytest.raises(TypeError):
>           checkout_order(**input_args)

tests\test_order_checkout_llm_v3b.py:223: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
whitebox_target\order_checkout.py:185: in checkout_order
    subtotal, total_weight, normalized = calculate_subtotal(items)
whitebox_target\order_checkout.py:92: in calculate_subtotal
    normalized = normalize_items(items)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

items = 'not a list'

    def normalize_items(items: list[dict]) -> list[dict]:
        if not isinstance(items, list) or not items:
>           raise ValueError("items must be a non-empty list")
E           ValueError: items must be a non-empty list

whitebox_target\order_checkout.py:36: ValueError
___________________ TestCheckoutOrderGenerated.test_tc_039 ____________________

self = <test_order_checkout_llm_v3b.TestCheckoutOrderGenerated object at 0x00000225DC55D220>

    def test_tc_039(self):
        # Express with valid inputs
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 10, 'unit_weight': 1.0}], 'region': 'local', 'membership': 'silver', 'coupon': 'SAVE10', 'express': True}
        expected_output = {'lines': 1, 'subtotal': 10.0, 'discount': 2.5, 'payable': 7.5, 'shipping': 18.0, 'total': 25.5, 'total_weight': 1.0, 'free_shipping': False, 'discount_strategy': 'stackable', 'risk_tag': 'NORMAL'}
>       assert checkout_order(**input_args) == expected_output
E       AssertionError: assert {'discount': ...ines': 1, ...} == {'discount': ...ines': 1, ...}
E         Omitting 7 identical items, use -vv to show
E         Differing items:
E         {'total': 27.5} != {'total': 25.5}
E         {'discount': 0.5} != {'discount': 2.5}
E         {'payable': 9.5} != {'payable': 7.5}
E         Full diff:
E           {...
E         
E         ...Full output truncated (20 lines hidden), use '-vv' to show

tests\test_order_checkout_llm_v3b.py:247: AssertionError
___________________ TestCheckoutOrderGenerated.test_tc_040 ____________________

self = <test_order_checkout_llm_v3b.TestCheckoutOrderGenerated object at 0x00000225DC55CEC0>

    def test_tc_040(self):
        # First_order with valid inputs
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 10, 'unit_weight': 1.0}], 'region': 'local', 'membership': 'silver', 'coupon': 'NEWUSER15', 'first_order': True}
        expected_output = {'lines': 1, 'subtotal': 10.0, 'discount': 7.5, 'payable': 2.5, 'shipping': 8.0, 'total': 10.5, 'total_weight': 1.0, 'free_shipping': False, 'discount_strategy': 'better_of_membership_or_newuser', 'risk_tag': 'NORMAL'}
>       assert checkout_order(**input_args) == expected_output
E       AssertionError: assert {'discount': ...ines': 1, ...} == {'discount': ...ines': 1, ...}
E         Omitting 7 identical items, use -vv to show
E         Differing items:
E         {'total': 17.5} != {'total': 10.5}
E         {'discount': 0.5} != {'discount': 7.5}
E         {'payable': 9.5} != {'payable': 2.5}
E         Full diff:
E           {...
E         
E         ...Full output truncated (20 lines hidden), use '-vv' to show

tests\test_order_checkout_llm_v3b.py:253: AssertionError
___________________ TestCheckoutOrderGenerated.test_tc_041 ____________________

self = <test_order_checkout_llm_v3b.TestCheckoutOrderGenerated object at 0x00000225DC55CA10>

    def test_tc_041(self):
        # Free shipping conditions met
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 10, 'unit_weight': 1.0}], 'region': 'local', 'membership': 'silver', 'coupon': 'FREESHIP', 'first_order': False}
        expected_output = {'lines': 1, 'subtotal': 10.0, 'discount': 0.0, 'payable': 10.0, 'shipping': 0.0, 'total': 10.0, 'total_weight': 1.0, 'free_shipping': True, 'discount_strategy': 'stackable', 'risk_tag': 'NORMAL'}
>       assert checkout_order(**input_args) == expected_output
E       AssertionError: assert {'discount': ...ines': 1, ...} == {'discount': ...ines': 1, ...}
E         Omitting 5 identical items, use -vv to show
E         Differing items:
E         {'payable': 9.5} != {'payable': 10.0}
E         {'shipping': 8.0} != {'shipping': 0.0}
E         {'free_shipping': False} != {'free_shipping': True}
E         {'discount': 0.5} != {'discount': 0.0}
E         {'total': 17.5} != {'total': 10.0}...
E         
E         ...Full output truncated (28 lines hidden), use '-vv' to show

tests\test_order_checkout_llm_v3b.py:259: AssertionError
___________________ TestCheckoutOrderGenerated.test_tc_042 ____________________

self = <test_order_checkout_llm_v3b.TestCheckoutOrderGenerated object at 0x00000225DC55DE80>

    def test_tc_042(self):
        # High value risk tag
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 500, 'unit_weight': 1.0}], 'region': 'local', 'membership': 'silver', 'coupon': 'SAVE10'}
        expected_output = {'lines': 1, 'subtotal': 500.0, 'discount': 25.0, 'payable': 475.0, 'shipping': 8.0, 'total': 483.0, 'total_weight': 1.0, 'free_shipping': False, 'discount_strategy': 'stackable', 'risk_tag': 'HIGH_VALUE'}
>       assert checkout_order(**input_args) == expected_output
E       AssertionError: assert {'discount': ...ines': 1, ...} == {'discount': ...ines': 1, ...}
E         Omitting 4 identical items, use -vv to show
E         Differing items:
E         {'risk_tag': 'NORMAL'} != {'risk_tag': 'HIGH_VALUE'}
E         {'payable': 465.0} != {'payable': 475.0}
E         {'shipping': 0.0} != {'shipping': 8.0}
E         {'free_shipping': True} != {'free_shipping': False}
E         {'discount': 35.0} != {'discount': 25.0}...
E         
E         ...Full output truncated (32 lines hidden), use '-vv' to show

tests\test_order_checkout_llm_v3b.py:265: AssertionError
___________________ TestCheckoutOrderGenerated.test_tc_043 ____________________

self = <test_order_checkout_llm_v3b.TestCheckoutOrderGenerated object at 0x00000225DC55DFA0>

    def test_tc_043(self):
        # Normal value risk tag
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 499, 'unit_weight': 1.0}], 'region': 'local', 'membership': 'silver', 'coupon': 'SAVE10'}
        expected_output = {'lines': 1, 'subtotal': 499.0, 'discount': 24.95, 'payable': 474.05, 'shipping': 8.0, 'total': 482.05, 'total_weight': 1.0, 'free_shipping': False, 'discount_strategy': 'stackable', 'risk_tag': 'NORMAL'}
>       assert checkout_order(**input_args) == expected_output
E       AssertionError: assert {'discount': ...ines': 1, ...} == {'discount': ...ines': 1, ...}
E         Omitting 5 identical items, use -vv to show
E         Differing items:
E         {'payable': 464.05} != {'payable': 474.05}
E         {'shipping': 0.0} != {'shipping': 8.0}
E         {'free_shipping': True} != {'free_shipping': False}
E         {'discount': 34.95} != {'discount': 24.95}
E         {'total': 464.05} != {'total': 482.05}...
E         
E         ...Full output truncated (28 lines hidden), use '-vv' to show

tests\test_order_checkout_llm_v3b.py:271: AssertionError

---------- coverage: platform win32, python 3.12.7-final-0 -----------
Name                                Stmts   Miss Branch BrPart  Cover   Missing
-------------------------------------------------------------------------------
whitebox_target\order_checkout.py     113      9     66     10    89%   42, 63, 68, 81, 83, 85->40, 108, 148, 150, 152
-------------------------------------------------------------------------------
TOTAL                                 113      9     66     10    89%

=========================== short test summary info ===========================
FAILED tests/test_order_checkout_llm_v3b.py::TestNormalizeItemsGenerated::test_tc_003
FAILED tests/test_order_checkout_llm_v3b.py::TestNormalizeItemsGenerated::test_tc_010
FAILED tests/test_order_checkout_llm_v3b.py::TestCalculateDiscountGenerated::test_tc_018
FAILED tests/test_order_checkout_llm_v3b.py::TestCalculateDiscountGenerated::test_tc_020
FAILED tests/test_order_checkout_llm_v3b.py::TestCalculateDiscountGenerated::test_tc_024
FAILED tests/test_order_checkout_llm_v3b.py::TestCheckoutOrderGenerated::test_tc_034
FAILED tests/test_order_checkout_llm_v3b.py::TestCheckoutOrderGenerated::test_tc_035
FAILED tests/test_order_checkout_llm_v3b.py::TestCheckoutOrderGenerated::test_tc_039
FAILED tests/test_order_checkout_llm_v3b.py::TestCheckoutOrderGenerated::test_tc_040
FAILED tests/test_order_checkout_llm_v3b.py::TestCheckoutOrderGenerated::test_tc_041
FAILED tests/test_order_checkout_llm_v3b.py::TestCheckoutOrderGenerated::test_tc_042
FAILED tests/test_order_checkout_llm_v3b.py::TestCheckoutOrderGenerated::test_tc_043
======================== 12 failed, 31 passed in 0.62s ========================

````

---

## 7. 基线记录（完整）

````markdown# LLM V3 基线记录（双LLM流程，订单结算模块）

## 1. 记录元信息

| 项目 | 内容 |
|---|---|
| 记录版本 | `LLM V3 Baseline (Dual-LLM)` |
| 记录日期 | `2026-04-16` |
| 目标模块 | `whitebox_target/order_checkout.py` |
| 流程模式 | `LLM-A Planner -> LLM-B Test Generator -> build-tests -> pytest` |
| 是否人工修改LLM输出 | 否（本轮保持“原始生成”） |
| 覆盖率统计口径 | 仅统计目标模块：`--cov=whitebox_target.order_checkout` |

---

## 2. 执行命令（可复现）

```powershell
python llm_pipeline_tool.py plan-prompt `
  --module whitebox_target/order_checkout.py `
  --requirements-file "docs/中等复杂案例-订单结算需求.md" `
  --planner-template llm_tool_materials/templates/plan_prompt_template.md `
  --plan-out llm_tool_materials/llm_plan_order_checkout_v1b.md `
  --prompt-out llm_tool_materials/generated_prompt_order_checkout_v3b.md `
  --env-file .env `
  --temperature 0.1 `
  --max-tokens 4096 `
  --timeout-seconds 180

python llm_pipeline_tool.py generate `
  --prompt-in llm_tool_materials/generated_prompt_order_checkout_v3b.md `
  --env-file .env `
  --llm-output llm_tool_materials/llm_output_order_checkout_v3b.md `
  --temperature 0.1 `
  --max-tokens 8192 `
  --timeout-seconds 300

python llm_pipeline_tool.py build-tests `
  --module whitebox_target/order_checkout.py `
  --llm-output llm_tool_materials/llm_output_order_checkout_v3b.md `
  --test-out tests/test_order_checkout_llm_v3b.py

$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
python -m pytest -p pytest_cov tests/test_order_checkout_llm_v3b.py -v `
  --cov=whitebox_target.order_checkout `
  --cov-branch `
  --cov-report=term-missing
```

---

## 3. V3 基线结果摘要

| 指标 | 数值 | 备注 |
|---|---:|---|
| Collected | 43 | 用例总数 |
| Passed | 31 | 通过数 |
| Failed | 12 | 失败数 |
| 通过率 | 72.1% | `31 / 43` |
| Cover（语句覆盖率） | 89% | 仅 `order_checkout.py` |
| Stmts / Miss | 113 / 9 | 较 V2 明显改善 |
| Branch / BrPart | 66 / 10 | 分支部分覆盖仍可继续优化 |
| Missing 行 | `42, 63, 68, 81, 83, 85->40, 108, 148, 150, 152` | 来自 pytest-cov 输出 |

---

## 4. 失败分类（V3）

| 类别 | 数量 | 代表用例 | 说明 |
|---|---:|---|---|
| 异常类型预期错误 | 2 | `TC_003`, `TC_035` | 代码实际抛 `ValueError`，用例预期写成 `TypeError` |
| 边界/校验规则预期错误 | 1 | `TC_010` | 合并后数量超过 99 应抛异常，预期误写为正常返回 |
| 折扣规则预期错误 | 3 | `TC_018`, `TC_020`, `TC_024` | `SAVE10` 阈值、`NEWUSER15` 策略、叠加计算存在偏差 |
| 结算联动预期错误 | 6 | `TC_034`, `TC_039`, `TC_040`, `TC_041`, `TC_042`, `TC_043` | 折扣/免邮/风险标签的组合预言不一致 |

---

## 5. V1 / V2 / V3 同口径对比（仅 order_checkout）

| 维度 | V1（单LLM） | V2（单LLM+增强Prompt） | V3（双LLM） | 结论 |
|---|---:|---:|---:|---|
| 用例总数 | 40 | 58 | 43 | V2 数量最多，V3 更紧凑 |
| 通过数 | 32 | 43 | 31 | 绝对通过数：V2 最高 |
| 失败数 | 8 | 15 | 12 | 失败数：V1 最少，V3 低于 V2 |
| 通过率 | 80.0% | 74.1% | 72.1% | 通过率：V1 > V2 > V3 |
| 覆盖率（Cover） | 94% | 77% | 89% | 覆盖率：V1 最高，V3 明显优于 V2 |
| Miss | 5 | 21 | 9 | V3 相比 V2 明显减少未覆盖语句 |
| BrPart | 5 | 14 | 10 | V3 分支完整性优于 V2 |

---

## 6. 进步性分析（V2 -> V3）

| 维度 | V2 | V3 | 变化 |
|---|---:|---:|---:|
| 覆盖率 | 77% | 89% | +12pp（显著提升） |
| 失败数 | 15 | 12 | -3（减少） |
| Miss | 21 | 9 | -12（显著减少） |
| BrPart | 14 | 10 | -4（改善） |
| 通过率 | 74.1% | 72.1% | -2.0pp（略降） |

**结论：**  
V3 的主要价值是“结构化流程稳定 + 覆盖能力恢复”。虽然通过率略低于 V2，但 V3 在覆盖率、未覆盖语句、失败总数三个核心指标上均优于 V2，说明“双LLM + 约束化提示词”对测试有效性有正向作用。

---

## 7. 可直接放报告的总结段

在 V3 阶段，我们将测试用例生成流程从单阶段 LLM 扩展为双阶段 LLM（Prompt Planner + Test Generator）。实验表明，该架构在不进行人工修订的前提下，能够稳定完成从需求/代码到测试文件生成的端到端执行。与 V2 相比，V3 在目标模块上的语句覆盖率由 77% 提升至 89%，未覆盖语句由 21 行降至 9 行，失败用例由 15 条降至 12 条，体现了双阶段提示词编译机制在提升覆盖有效性方面的作用。与此同时，V3 通过率略低于 V2，说明 oracle 精度仍是后续改进重点，下一步可通过轻量规则校验与最小人工修订（V3.1）继续优化。

---

## 8. 下一步建议（V3.1）

| 优先级 | 动作 | 预期收益 |
|---|---|---|
| P0 | 修正 12 条失败用例的预期值（不改被测代码） | 直接提升通过率 |
| P0 | 在 Planner 中加入“异常类型映射表”约束 | 降低 `ValueError/TypeError` 误判 |
| P1 | 在 TestGen 输出前加“公式回算检查”提示 | 降低折扣与运费预言错误 |
| P1 | 增加条件覆盖与路径覆盖的结构化目标字段 | 强化白盒目标可度量性 |
| P2 | 产出 V3.1 与 V1/V2/V3 的最终对比页 | 支撑答辩展示与结论 |


````

---

## 8. 归档说明

| 项目 | 说明 |
|---|---|
| 归档策略 | 原样收录，不改写原始内容 |
| 用途 | 课程作业提交、过程追溯、复现实验 |
| 注意事项 | 若后续进行 V3.1 人工修订，请另起新归档文件，避免覆盖本基线 |
