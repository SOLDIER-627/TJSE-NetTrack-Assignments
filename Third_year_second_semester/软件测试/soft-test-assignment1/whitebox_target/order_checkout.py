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
