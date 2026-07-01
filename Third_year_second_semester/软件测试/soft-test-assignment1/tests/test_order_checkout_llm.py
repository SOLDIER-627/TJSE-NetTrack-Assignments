"""Auto-generated tests by llm_pipeline_tool.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from whitebox_target.order_checkout import _round2, calculate_discount, calculate_shipping, calculate_subtotal, checkout_order, normalize_items

class TestRound2Generated:
    def test_tc_001(self):
        # Test rounding with positive value
        input_args = {'value': 9.9999999}
        expected_output = 10.0
        assert _round2(**input_args) == expected_output

    def test_tc_002(self):
        # Test rounding with negative value
        input_args = {'value': -9.9999999}
        expected_output = -10.0
        assert _round2(**input_args) == expected_output

    def test_tc_003(self):
        # Test rounding with zero
        input_args = {'value': 0.0}
        expected_output = 0.0
        assert _round2(**input_args) == expected_output

class TestNormalizeItemsGenerated:
    def test_tc_101(self):
        # Test valid input with multiple items
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 10}, {'sku': 'SKU1', 'qty': 2, 'unit_price': 10}]}
        expected_output = [{'sku': 'SKU1', 'qty': 3, 'unit_price': 10.0, 'unit_weight': 0.0}]
        assert normalize_items(**input_args) == expected_output

    def test_tc_102(self):
        # Test invalid input with empty list
        input_args = {'items': []}
        with pytest.raises(ValueError):
            normalize_items(**input_args)

    def test_tc_103(self):
        # Test invalid input with non-list type
        input_args = {'items': 'not a list'}
        with pytest.raises(TypeError):
            normalize_items(**input_args)

    def test_tc_104(self):
        # Test invalid item with non-dict type
        input_args = {'items': [123]}
        with pytest.raises(TypeError):
            normalize_items(**input_args)

    def test_tc_105(self):
        # Test invalid sku with empty string
        input_args = {'items': [{'sku': '', 'qty': 1, 'unit_price': 10}]}
        with pytest.raises(ValueError):
            normalize_items(**input_args)

    def test_tc_106(self):
        # Test invalid qty with negative value
        input_args = {'items': [{'sku': 'SKU1', 'qty': -1, 'unit_price': 10}]}
        with pytest.raises(ValueError):
            normalize_items(**input_args)

    def test_tc_107(self):
        # Test invalid unit_price with negative value
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': -10}]}
        with pytest.raises(ValueError):
            normalize_items(**input_args)

    def test_tc_108(self):
        # Test invalid unit_weight with negative value
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 10, 'unit_weight': -1}]}
        with pytest.raises(ValueError):
            normalize_items(**input_args)

    def test_tc_109(self):
        # Test merging with different unit prices
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 10}, {'sku': 'SKU1', 'qty': 1, 'unit_price': 20}]}
        with pytest.raises(ValueError):
            normalize_items(**input_args)

    def test_tc_110(self):
        # Test merging with different unit weights
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 10, 'unit_weight': 1}, {'sku': 'SKU1', 'qty': 1, 'unit_price': 10, 'unit_weight': 2}]}
        with pytest.raises(ValueError):
            normalize_items(**input_args)

    def test_tc_111(self):
        # Test merging with exceeding max qty
        input_args = {'items': [{'sku': 'SKU1', 'qty': 50, 'unit_price': 10}, {'sku': 'SKU1', 'qty': 50, 'unit_price': 10}]}
        with pytest.raises(ValueError):
            normalize_items(**input_args)

class TestCalculateSubtotalGenerated:
    def test_tc_201(self):
        # Test valid input with multiple items
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 10}, {'sku': 'SKU2', 'qty': 2, 'unit_price': 20}]}
        expected_output = (50.0, 0.0, [{'sku': 'SKU1', 'qty': 1, 'unit_price': 10.0, 'unit_weight': 0.0}, {'sku': 'SKU2', 'qty': 2, 'unit_price': 20.0, 'unit_weight': 0.0}])
        assert calculate_subtotal(**input_args) == expected_output

    def test_tc_202(self):
        # Test empty list after normalization
        input_args = {'items': [{'sku': 'SKU1', 'qty': 0, 'unit_price': 10}]}
        expected_output = (0.0, 0.0, [{'sku': 'SKU1', 'qty': 0, 'unit_price': 10.0, 'unit_weight': 0.0}])
        assert calculate_subtotal(**input_args) == expected_output

class TestCalculateDiscountGenerated:
    def test_tc_301(self):
        # Test membership discount with valid input
        input_args = {'subtotal': 100, 'membership': 'silver'}
        expected_output = (5.0, 'stackable')
        assert calculate_discount(**input_args) == expected_output

    def test_tc_302(self):
        # Test invalid membership type
        input_args = {'subtotal': 100, 'membership': 'platinum'}
        with pytest.raises(ValueError):
            calculate_discount(**input_args)

    def test_tc_303(self):
        # Test coupon discount with SAVE10
        input_args = {'subtotal': 150, 'coupon': 'SAVE10'}
        expected_output = (10.0, 'stackable')
        assert calculate_discount(**input_args) == expected_output

    def test_tc_304(self):
        # Test coupon discount with NEWUSER15
        input_args = {'subtotal': 60, 'coupon': 'NEWUSER15', 'first_order': True}
        expected_output = (9.0, 'better_of_membership_or_newuser')
        assert calculate_discount(**input_args) == expected_output

    def test_tc_305(self):
        # Test coupon discount with HALF20
        input_args = {'subtotal': 250, 'coupon': 'HALF20'}
        expected_output = (20.0, 'stackable')
        assert calculate_discount(**input_args) == expected_output

    def test_tc_306(self):
        # Test coupon discount with FREESHIP
        input_args = {'subtotal': 60, 'coupon': 'FREESHIP'}
        expected_output = (0.0, 'stackable')
        assert calculate_discount(**input_args) == expected_output

    def test_tc_307(self):
        # Test invalid coupon type
        input_args = {'subtotal': 100, 'coupon': 'INVALID'}
        with pytest.raises(ValueError):
            calculate_discount(**input_args)

    def test_tc_308(self):
        # Test discount stacking with membership and SAVE10
        input_args = {'subtotal': 150, 'membership': 'silver', 'coupon': 'SAVE10'}
        expected_output = (15.0, 'stackable')
        assert calculate_discount(**input_args) == expected_output

    def test_tc_309(self):
        # Test discount stacking with membership and NEWUSER15
        input_args = {'subtotal': 60, 'membership': 'silver', 'coupon': 'NEWUSER15', 'first_order': True}
        expected_output = (15.0, 'better_of_membership_or_newuser')
        assert calculate_discount(**input_args) == expected_output

    def test_tc_310(self):
        # Test discount with invalid subtotal
        input_args = {'subtotal': -10, 'membership': 'silver'}
        with pytest.raises(ValueError):
            calculate_discount(**input_args)

class TestCalculateShippingGenerated:
    def test_tc_401(self):
        # Test local region with no express and no weight
        input_args = {'payable_amount': 50, 'total_weight': 0, 'region': 'local'}
        expected_output = (8.0, False)
        assert calculate_shipping(**input_args) == expected_output

    def test_tc_402(self):
        # Test domestic region with express and weight
        input_args = {'payable_amount': 50, 'total_weight': 10, 'region': 'domestic', 'express': True}
        expected_output = (22.0, False)
        assert calculate_shipping(**input_args) == expected_output

    def test_tc_403(self):
        # Test remote region with no express and weight
        input_args = {'payable_amount': 50, 'total_weight': 10, 'region': 'remote'}
        expected_output = (42.0, False)
        assert calculate_shipping(**input_args) == expected_output

    def test_tc_404(self):
        # Test free shipping with local region and payable amount >= 88
        input_args = {'payable_amount': 90, 'total_weight': 0, 'region': 'local'}
        expected_output = (0.0, True)
        assert calculate_shipping(**input_args) == expected_output

    def test_tc_405(self):
        # Test free shipping with FREESHIP coupon
        input_args = {'payable_amount': 60, 'total_weight': 0, 'region': 'domestic', 'coupon': 'FREESHIP'}
        expected_output = (0.0, True)
        assert calculate_shipping(**input_args) == expected_output

    def test_tc_406(self):
        # Test invalid region type
        input_args = {'payable_amount': 50, 'total_weight': 0, 'region': 'invalid'}
        with pytest.raises(ValueError):
            calculate_shipping(**input_args)

    def test_tc_407(self):
        # Test invalid payable amount
        input_args = {'payable_amount': -10, 'total_weight': 0, 'region': 'local'}
        with pytest.raises(ValueError):
            calculate_shipping(**input_args)

    def test_tc_408(self):
        # Test invalid total weight
        input_args = {'payable_amount': 50, 'total_weight': -1, 'region': 'local'}
        with pytest.raises(ValueError):
            calculate_shipping(**input_args)

class TestCheckoutOrderGenerated:
    def test_tc_501(self):
        # Test full valid scenario
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 50}, {'sku': 'SKU2', 'qty': 1, 'unit_price': 50}], 'region': 'domestic', 'membership': 'gold', 'coupon': 'SAVE10', 'express': True, 'first_order': False}
        expected_output = {'lines': 2, 'subtotal': 100.0, 'discount': 20.0, 'payable': 80.0, 'shipping': 22.0, 'total': 102.0, 'total_weight': 0.0, 'free_shipping': False, 'discount_strategy': 'stackable', 'risk_tag': 'NORMAL'}
        assert checkout_order(**input_args) == expected_output

    def test_tc_502(self):
        # Test high value order
        input_args = {'items': [{'sku': 'SKU1', 'qty': 10, 'unit_price': 50}], 'region': 'domestic', 'membership': 'gold', 'coupon': 'SAVE10', 'express': False, 'first_order': False}
        expected_output = {'lines': 1, 'subtotal': 500.0, 'discount': 75.0, 'payable': 425.0, 'shipping': 12.0, 'total': 437.0, 'total_weight': 0.0, 'free_shipping': False, 'discount_strategy': 'stackable', 'risk_tag': 'HIGH_VALUE'}
        assert checkout_order(**input_args) == expected_output

    def test_tc_503(self):
        # Test local region with first order and NEWUSER15 coupon
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 60}], 'region': 'local', 'membership': 'none', 'coupon': 'NEWUSER15', 'express': False, 'first_order': True}
        expected_output = {'lines': 1, 'subtotal': 60.0, 'discount': 9.0, 'payable': 51.0, 'shipping': 8.0, 'total': 59.0, 'total_weight': 0.0, 'free_shipping': False, 'discount_strategy': 'better_of_membership_or_newuser', 'risk_tag': 'NORMAL'}
        assert checkout_order(**input_args) == expected_output

    def test_tc_504(self):
        # Test remote region with FREESHIP coupon
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 60}], 'region': 'remote', 'membership': 'none', 'coupon': 'FREESHIP', 'express': False, 'first_order': False}
        expected_output = {'lines': 1, 'subtotal': 60.0, 'discount': 0.0, 'payable': 60.0, 'shipping': 20.0, 'total': 80.0, 'total_weight': 0.0, 'free_shipping': False, 'discount_strategy': 'stackable', 'risk_tag': 'NORMAL'}
        assert checkout_order(**input_args) == expected_output

    def test_tc_505(self):
        # Test invalid input with empty items
        input_args = {'items': [], 'region': 'domestic', 'membership': 'gold', 'coupon': 'SAVE10', 'express': True, 'first_order': False}
        with pytest.raises(ValueError):
            checkout_order(**input_args)

    def test_tc_506(self):
        # Test invalid input with invalid region
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 50}], 'region': 'invalid', 'membership': 'gold', 'coupon': 'SAVE10', 'express': True, 'first_order': False}
        with pytest.raises(ValueError):
            checkout_order(**input_args)
