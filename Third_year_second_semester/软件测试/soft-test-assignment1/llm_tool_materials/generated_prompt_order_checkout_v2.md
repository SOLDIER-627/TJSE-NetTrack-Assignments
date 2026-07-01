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

================ V2 ENHANCED INSTRUCTIONS (FOR TEST QUALITY) ================

你现在执行“白盒 + 需求驱动”的联合测试设计。请严格遵守以下流程并只输出一个 `json` 代码块。

[目标]
1) 提高分支覆盖与异常路径覆盖；
2) 降低“预期值错误（oracle error）”；
3) 提高输出可解析性，避免 build-tests 失败。

[步骤A：白盒分支分析]
- 对每个函数先列出关键判定点与分支（if/elif/else、异常分支）。
- 必须覆盖：正常路径、边界路径、异常路径。

[步骤B：黑盒测试设计方法]
- 使用等价类划分（有效类/无效类）。
- 使用边界值分析（特别是 49/50、87.99/88、99/100、199/200、qty=0/1/99/100）。
- 对组合规则使用判定表（membership × coupon × first_order；region × express × payable × weight）。

[步骤C：测试预期值（Oracle）校验]
- 所有数值型 expected_output 必须按代码规则手工演算后填写。
- 对每条涉及金额/运费/折扣的用例，先内部计算，再输出。
- 不允许“猜测预期值”。

[关键业务公式（必须严格使用）]
1) 折扣：
- membership_discount = subtotal * MEMBERSHIP_DISCOUNT[membership]
- SAVE10: subtotal>=100 时 coupon_discount=10，否则0
- NEWUSER15: first_order 且 subtotal>=50 时 coupon_discount=subtotal*0.15，否则0
- HALF20: subtotal>=200 时 coupon_discount=min(subtotal*0.5,20)，否则0
- NEWUSER15 与 membership 不可叠加：取 max(membership_discount, coupon_discount)
- 其他券与 membership 可叠加：membership_discount + coupon_discount
- total_discount <= subtotal

2) 运费：
- shipping = SHIPPING_BASE[region]
- express=True 时 shipping += 10
- total_weight>5 时 shipping += ceil(total_weight-5)*2
- 非加急时：
  - payable_amount>=88 且 region!=remote => free_shipping=True
  - coupon==FREESHIP 且 payable_amount>=50 => free_shipping=True
- free_shipping=True 时 shipping=0

3) 风险标签：
- risk_tag = HIGH_VALUE 当且仅当 total>=500（注意：不是 subtotal）

[易错点约束（避免V1常见错误）]
- normalize_items(items不是list) 抛 ValueError，不是 TypeError。
- qty<=0 或 qty>99 抛 ValueError。
- subtotal=150, membership=silver, coupon=SAVE10 => discount=17.5（不是15）。
- subtotal=60, membership=silver, coupon=NEWUSER15, first_order=True => discount=9.0（不是15）。
- shipping(domestic, express=True, weight=10, payable=50)=32.0。
- shipping(remote, express=False, weight=10, payable=50)=30.0。
- checkout_order 的 HIGH_VALUE 由 total>=500 判定。
- FREESHIP 在非加急且 payable>=50 时可免邮（代码未限制 remote）。

[输出格式要求]
- 只输出一个 ```json ... ``` 代码块，不输出其他解释文字。
- 顶层结构保持：
  {
    "module": "...",
    "functions": [...],
    "coverage_summary": {...}
  }
- expected_exception 仅使用：null / "ValueError" / "TypeError" / "Exception"
- 如果函数返回 tuple，expected_output 使用 Python tuple 形式。
- 不要输出无法解析的注释、占位符或省略号。
- 每个函数至少 6 条测试；核心函数（calculate_discount/calculate_shipping/checkout_order）至少 10 条。

[输出规模与格式硬约束]
- 总测试用例数不超过 42。
- _round2: 4条；normalize_items: 8条；calculate_subtotal: 6条；
- calculate_discount: 8条；calculate_shipping: 8条；checkout_order: 8条。
- 只输出一个完整的 ```json ... ``` 代码块，必须闭合。
- expected_exception 只能是 null / "ValueError" / "TypeError" / "Exception"（必须带双引号）。
- 禁止输出未加引号异常名、注释、占位符、省略号。
