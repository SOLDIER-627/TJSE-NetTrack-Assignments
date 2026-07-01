"""
中等复杂案例基线测试（人工版）。

说明：
- 该文件作为传统测试基线，可用于和 LLM 生成测试做对比。
- 这份基线用例故意保持“中等规模”，不追求满覆盖。
"""

from whitebox_target.order_checkout import checkout_order


def test_checkout_basic_local():
    result = checkout_order(
        items=[{"sku": "A1", "qty": 2, "unit_price": 20, "unit_weight": 1.0}],
        region="local",
    )
    assert result["subtotal"] == 40.0
    assert result["discount"] == 0.0
    assert result["shipping"] == 8.0
    assert result["total"] == 48.0
    assert result["risk_tag"] == "NORMAL"


def test_checkout_save10_coupon():
    result = checkout_order(
        items=[{"sku": "A1", "qty": 5, "unit_price": 25, "unit_weight": 1.0}],
        region="domestic",
        coupon="SAVE10",
    )
    assert result["subtotal"] == 125.0
    assert result["discount"] == 10.0
    assert result["shipping"] == 0.0
    assert result["free_shipping"] is True


def test_checkout_newuser_vs_membership_take_better_discount():
    result = checkout_order(
        items=[{"sku": "A1", "qty": 4, "unit_price": 20, "unit_weight": 0.5}],
        region="domestic",
        membership="silver",
        coupon="NEWUSER15",
        first_order=True,
    )
    # subtotal=80, silver=4, newuser=12 => take 12
    assert result["discount"] == 12.0
    assert result["discount_strategy"] == "better_of_membership_or_newuser"


def test_checkout_express_disables_free_shipping():
    result = checkout_order(
        items=[{"sku": "A1", "qty": 3, "unit_price": 40, "unit_weight": 1.0}],
        region="local",
        express=True,
    )
    assert result["subtotal"] == 120.0
    assert result["shipping"] == 18.0
    assert result["free_shipping"] is False


def test_checkout_remote_not_eligible_for_threshold_free_shipping():
    result = checkout_order(
        items=[{"sku": "A1", "qty": 4, "unit_price": 30, "unit_weight": 0.5}],
        region="remote",
    )
    assert result["subtotal"] == 120.0
    assert result["shipping"] == 20.0
    assert result["free_shipping"] is False


def test_checkout_freeship_coupon_works_when_non_express():
    result = checkout_order(
        items=[{"sku": "A1", "qty": 2, "unit_price": 30, "unit_weight": 1.0}],
        region="domestic",
        coupon="FREESHIP",
        express=False,
    )
    assert result["payable"] == 60.0
    assert result["shipping"] == 0.0
    assert result["free_shipping"] is True


def test_checkout_merge_same_sku():
    result = checkout_order(
        items=[
            {"sku": "a1", "qty": 2, "unit_price": 10, "unit_weight": 1.0},
            {"sku": "A1", "qty": 3, "unit_price": 10, "unit_weight": 1.0},
        ],
        region="local",
    )
    assert result["lines"] == 1
    assert result["subtotal"] == 50.0


def test_checkout_weight_surcharge():
    result = checkout_order(
        items=[{"sku": "A1", "qty": 3, "unit_price": 20, "unit_weight": 2.0}],
        region="remote",
    )
    # total_weight=6, remote base=20, overweight +2
    assert result["total_weight"] == 6.0
    assert result["shipping"] == 22.0


def test_checkout_high_value_tag():
    result = checkout_order(
        items=[{"sku": "A1", "qty": 6, "unit_price": 100, "unit_weight": 1.0}],
        region="remote",
        membership="none",
        coupon="NO_DISCOUNT",
    )
    assert result["total"] >= 500
    assert result["risk_tag"] == "HIGH_VALUE"
