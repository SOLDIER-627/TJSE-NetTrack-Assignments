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

