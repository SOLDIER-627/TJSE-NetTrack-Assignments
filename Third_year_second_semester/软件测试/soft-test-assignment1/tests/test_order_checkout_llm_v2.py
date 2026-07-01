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

    def test_tc_004(self):
        # Test rounding with large number
        input_args = {'value': 123456789.9999999}
        expected_output = 123456790.0
        assert _round2(**input_args) == expected_output

    def test_tc_005(self):
        # Test rounding with exact integer
        input_args = {'value': 100}
        expected_output = 100.0
        assert _round2(**input_args) == expected_output

    def test_tc_006(self):
        # Test rounding with very small number
        input_args = {'value': 1e-07}
        expected_output = 0.0
        assert _round2(**input_args) == expected_output

class TestNormalizeItemsGenerated:
    def test_tc_101(self):
        # Valid items input
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 10}, {'sku': 'SKU1', 'qty': 2}]}
        expected_output = [{'sku': 'SKU1', 'qty': 3, 'unit_price': 10.0, 'unit_weight': 0.0}]
        assert normalize_items(**input_args) == expected_output

    def test_tc_102(self):
        # Items is not a list
        input_args = {'items': 'not_a_list'}
        with pytest.raises(ValueError):
            normalize_items(**input_args)

    def test_tc_103(self):
        # Empty items list
        input_args = {'items': []}
        with pytest.raises(ValueError):
            normalize_items(**input_args)

    def test_tc_104(self):
        # Item is not a dict
        input_args = {'items': ['not_a_dict']}
        with pytest.raises(TypeError):
            normalize_items(**input_args)

    def test_tc_105(self):
        # Missing required fields
        input_args = {'items': [{'sku': 'SKU1'}]}
        with pytest.raises(TypeError):
            normalize_items(**input_args)

    def test_tc_106(self):
        # Invalid sku (empty after stripping)
        input_args = {'items': [{'sku': '   ', 'qty': 1, 'unit_price': 10}]}
        with pytest.raises(ValueError):
            normalize_items(**input_args)

    def test_tc_107(self):
        # Invalid qty (zero)
        input_args = {'items': [{'sku': 'SKU1', 'qty': 0, 'unit_price': 10}]}
        with pytest.raises(ValueError):
            normalize_items(**input_args)

    def test_tc_108(self):
        # Invalid qty (negative)
        input_args = {'items': [{'sku': 'SKU1', 'qty': -1, 'unit_price': 10}]}
        with pytest.raises(ValueError):
            normalize_items(**input_args)

    def test_tc_109(self):
        # Invalid unit_price (negative)
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': -10}]}
        with pytest.raises(ValueError):
            normalize_items(**input_args)

    def test_tc_110(self):
        # Invalid unit_weight (negative)
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 10, 'unit_weight': -1}]}
        with pytest.raises(ValueError):
            normalize_items(**input_args)

class TestCalculateSubtotalGenerated:
    def test_tc_201(self):
        # Valid items with positive prices
        input_args = {'items': [{'sku': 'SKU1', 'qty': 2, 'unit_price': 50}]}
        expected_output = (100.0, 0.0, [{'sku': 'SKU1', 'qty': 2, 'unit_price': 50.0, 'unit_weight': 0.0}])
        assert calculate_subtotal(**input_args) == expected_output

    def test_tc_202(self):
        # Items with zero price
        input_args = {'items': [{'sku': 'SKU1', 'qty': 2, 'unit_price': 0}]}
        expected_output = (0.0, 0.0, [{'sku': 'SKU1', 'qty': 2, 'unit_price': 0.0, 'unit_weight': 0.0}])
        assert calculate_subtotal(**input_args) == expected_output

    def test_tc_203(self):
        # Items with negative price
        input_args = {'items': [{'sku': 'SKU1', 'qty': 2, 'unit_price': -50}]}
        with pytest.raises(ValueError):
            calculate_subtotal(**input_args)

    def test_tc_204(self):
        # Items with mixed prices
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 50}, {'sku': 'SKU1', 'qty': 1, 'unit_price': 60}]}
        expected_output = (110.0, 0.0, [{'sku': 'SKU1', 'qty': 2, 'unit_price': 55.0, 'unit_weight': 0.0}])
        assert calculate_subtotal(**input_args) == expected_output

    def test_tc_205(self):
        # Items with weight
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 50, 'unit_weight': 1.0}]}
        expected_output = (50.0, 1.0, [{'sku': 'SKU1', 'qty': 1, 'unit_price': 50.0, 'unit_weight': 1.0}])
        assert calculate_subtotal(**input_args) == expected_output

    def test_tc_206(self):
        # Items with negative weight
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 50, 'unit_weight': -1.0}]}
        with pytest.raises(ValueError):
            calculate_subtotal(**input_args)

class TestCalculateDiscountGenerated:
    def test_tc_301(self):
        # No discount
        input_args = {'subtotal': 50, 'membership': 'none', 'coupon': 'NO_DISCOUNT'}
        expected_output = (0.0, 'stackable')
        assert calculate_discount(**input_args) == expected_output

    def test_tc_302(self):
        # Silver membership discount
        input_args = {'subtotal': 100, 'membership': 'silver'}
        expected_output = (5.0, 'stackable')
        assert calculate_discount(**input_args) == expected_output

    def test_tc_303(self):
        # Gold membership discount
        input_args = {'subtotal': 150, 'membership': 'gold'}
        expected_output = (15.0, 'stackable')
        assert calculate_discount(**input_args) == expected_output

    def test_tc_304(self):
        # VIP membership discount
        input_args = {'subtotal': 200, 'membership': 'vip'}
        expected_output = (30.0, 'stackable')
        assert calculate_discount(**input_args) == expected_output

    def test_tc_305(self):
        # SAVE10 coupon
        input_args = {'subtotal': 50, 'coupon': 'SAVE10'}
        expected_output = (0.0, 'stackable')
        assert calculate_discount(**input_args) == expected_output

    def test_tc_306(self):
        # SAVE10 coupon with subtotal >= 100
        input_args = {'subtotal': 100, 'coupon': 'SAVE10'}
        expected_output = (10.0, 'stackable')
        assert calculate_discount(**input_args) == expected_output

    def test_tc_307(self):
        # NEWUSER15 coupon with first_order
        input_args = {'subtotal': 50, 'coupon': 'NEWUSER15', 'first_order': True}
        expected_output = (7.5, 'better_of_membership_or_newuser')
        assert calculate_discount(**input_args) == expected_output

    def test_tc_308(self):
        # NEWUSER15 coupon without first_order
        input_args = {'subtotal': 50, 'coupon': 'NEWUSER15', 'first_order': False}
        expected_output = (0.0, 'stackable')
        assert calculate_discount(**input_args) == expected_output

    def test_tc_309(self):
        # HALF20 coupon with subtotal >= 200
        input_args = {'subtotal': 200, 'coupon': 'HALF20'}
        expected_output = (20.0, 'stackable')
        assert calculate_discount(**input_args) == expected_output

    def test_tc_310(self):
        # HALF20 coupon with subtotal < 200
        input_args = {'subtotal': 150, 'coupon': 'HALF20'}
        expected_output = (7.5, 'stackable')
        assert calculate_discount(**input_args) == expected_output

    def test_tc_311(self):
        # FREESHIP coupon
        input_args = {'subtotal': 50, 'coupon': 'FREESHIP'}
        expected_output = (0.0, 'stackable')
        assert calculate_discount(**input_args) == expected_output

    def test_tc_312(self):
        # Invalid coupon
        input_args = {'subtotal': 50, 'coupon': 'INVALID'}
        with pytest.raises(ValueError):
            calculate_discount(**input_args)

class TestCalculateShippingGenerated:
    def test_tc_401(self):
        # Local region without express
        input_args = {'payable_amount': 50, 'total_weight': 3, 'region': 'local'}
        expected_output = (8.0, False)
        assert calculate_shipping(**input_args) == expected_output

    def test_tc_402(self):
        # Domestic region with express
        input_args = {'payable_amount': 50, 'total_weight': 3, 'region': 'domestic', 'express': True}
        expected_output = (22.0, False)
        assert calculate_shipping(**input_args) == expected_output

    def test_tc_403(self):
        # Remote region with weight > 5kg
        input_args = {'payable_amount': 50, 'total_weight': 6, 'region': 'remote'}
        expected_output = (32.0, False)
        assert calculate_shipping(**input_args) == expected_output

    def test_tc_404(self):
        # Local region with weight > 5kg
        input_args = {'payable_amount': 50, 'total_weight': 6, 'region': 'local'}
        expected_output = (10.0, False)
        assert calculate_shipping(**input_args) == expected_output

    def test_tc_405(self):
        # Domestic region with weight > 5kg
        input_args = {'payable_amount': 50, 'total_weight': 6, 'region': 'domestic'}
        expected_output = (14.0, False)
        assert calculate_shipping(**input_args) == expected_output

    def test_tc_406(self):
        # Local region with payable >= 88
        input_args = {'payable_amount': 88, 'total_weight': 3, 'region': 'local'}
        expected_output = (0.0, True)
        assert calculate_shipping(**input_args) == expected_output

    def test_tc_407(self):
        # Domestic region with payable >= 88
        input_args = {'payable_amount': 88, 'total_weight': 3, 'region': 'domestic'}
        expected_output = (0.0, True)
        assert calculate_shipping(**input_args) == expected_output

    def test_tc_408(self):
        # Remote region with payable >= 88
        input_args = {'payable_amount': 88, 'total_weight': 3, 'region': 'remote'}
        expected_output = (20.0, False)
        assert calculate_shipping(**input_args) == expected_output

    def test_tc_409(self):
        # FREESHIP coupon with payable >= 50
        input_args = {'payable_amount': 50, 'total_weight': 3, 'region': 'domestic', 'coupon': 'FREESHIP'}
        expected_output = (0.0, True)
        assert calculate_shipping(**input_args) == expected_output

    def test_tc_410(self):
        # Express with weight > 5kg
        input_args = {'payable_amount': 50, 'total_weight': 6, 'region': 'domestic', 'express': True}
        expected_output = (32.0, False)
        assert calculate_shipping(**input_args) == expected_output

    def test_tc_411(self):
        # Invalid region
        input_args = {'payable_amount': 50, 'total_weight': 3, 'region': 'invalid'}
        with pytest.raises(ValueError):
            calculate_shipping(**input_args)

    def test_tc_412(self):
        # Total weight <= 5kg with express
        input_args = {'payable_amount': 50, 'total_weight': 5, 'region': 'domestic', 'express': True}
        expected_output = (22.0, False)
        assert calculate_shipping(**input_args) == expected_output

class TestCheckoutOrderGenerated:
    def test_tc_501(self):
        # Basic order
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 50}], 'region': 'domestic', 'membership': 'silver', 'coupon': 'SAVE10', 'express': False, 'first_order': False}
        expected_output = {'lines': 1, 'subtotal': 50.0, 'discount': 10.0, 'payable': 40.0, 'shipping': 12.0, 'total': 52.0, 'total_weight': 0.0, 'free_shipping': False, 'discount_strategy': 'stackable', 'risk_tag': 'NORMAL'}
        assert checkout_order(**input_args) == expected_output

    def test_tc_502(self):
        # Order with weight > 5kg
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 50, 'unit_weight': 6}], 'region': 'domestic', 'membership': 'silver', 'coupon': 'SAVE10', 'express': False, 'first_order': False}
        expected_output = {'lines': 1, 'subtotal': 50.0, 'discount': 10.0, 'payable': 40.0, 'shipping': 14.0, 'total': 54.0, 'total_weight': 6.0, 'free_shipping': False, 'discount_strategy': 'stackable', 'risk_tag': 'NORMAL'}
        assert checkout_order(**input_args) == expected_output

    def test_tc_503(self):
        # Order with express
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 50}], 'region': 'domestic', 'membership': 'silver', 'coupon': 'SAVE10', 'express': True, 'first_order': False}
        expected_output = {'lines': 1, 'subtotal': 50.0, 'discount': 10.0, 'payable': 40.0, 'shipping': 22.0, 'total': 62.0, 'total_weight': 0.0, 'free_shipping': False, 'discount_strategy': 'stackable', 'risk_tag': 'NORMAL'}
        assert checkout_order(**input_args) == expected_output

    def test_tc_504(self):
        # Order with first_order and NEWUSER15
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 50}], 'region': 'domestic', 'membership': 'silver', 'coupon': 'NEWUSER15', 'express': False, 'first_order': True}
        expected_output = {'lines': 1, 'subtotal': 50.0, 'discount': 7.5, 'payable': 42.5, 'shipping': 12.0, 'total': 54.5, 'total_weight': 0.0, 'free_shipping': False, 'discount_strategy': 'better_of_membership_or_newuser', 'risk_tag': 'NORMAL'}
        assert checkout_order(**input_args) == expected_output

    def test_tc_505(self):
        # Order with FREESHIP coupon
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 50}], 'region': 'domestic', 'membership': 'silver', 'coupon': 'FREESHIP', 'express': False, 'first_order': False}
        expected_output = {'lines': 1, 'subtotal': 50.0, 'discount': 10.0, 'payable': 40.0, 'shipping': 0.0, 'total': 40.0, 'total_weight': 0.0, 'free_shipping': True, 'discount_strategy': 'stackable', 'risk_tag': 'NORMAL'}
        assert checkout_order(**input_args) == expected_output

    def test_tc_506(self):
        # Order with total >= 500
        input_args = {'items': [{'sku': 'SKU1', 'qty': 10, 'unit_price': 50}], 'region': 'domestic', 'membership': 'silver', 'coupon': 'SAVE10', 'express': False, 'first_order': False}
        expected_output = {'lines': 1, 'subtotal': 500.0, 'discount': 10.0, 'payable': 490.0, 'shipping': 12.0, 'total': 502.0, 'total_weight': 0.0, 'free_shipping': False, 'discount_strategy': 'stackable', 'risk_tag': 'HIGH_VALUE'}
        assert checkout_order(**input_args) == expected_output

    def test_tc_507(self):
        # Order with total < 500
        input_args = {'items': [{'sku': 'SKU1', 'qty': 10, 'unit_price': 49.9}], 'region': 'domestic', 'membership': 'silver', 'coupon': 'SAVE10', 'express': False, 'first_order': False}
        expected_output = {'lines': 1, 'subtotal': 499.0, 'discount': 10.0, 'payable': 489.0, 'shipping': 12.0, 'total': 501.0, 'total_weight': 0.0, 'free_shipping': False, 'discount_strategy': 'stackable', 'risk_tag': 'NORMAL'}
        assert checkout_order(**input_args) == expected_output

    def test_tc_508(self):
        # Order with invalid items
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 50, 'unit_weight': -1}], 'region': 'domestic', 'membership': 'silver', 'coupon': 'SAVE10', 'express': False, 'first_order': False}
        with pytest.raises(ValueError):
            checkout_order(**input_args)

    def test_tc_509(self):
        # Order with invalid region
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 50}], 'region': 'invalid', 'membership': 'silver', 'coupon': 'SAVE10', 'express': False, 'first_order': False}
        with pytest.raises(ValueError):
            checkout_order(**input_args)

    def test_tc_510(self):
        # Order with invalid coupon
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 50}], 'region': 'domestic', 'membership': 'silver', 'coupon': 'INVALID', 'express': False, 'first_order': False}
        with pytest.raises(ValueError):
            checkout_order(**input_args)

    def test_tc_511(self):
        # Order with empty items
        input_args = {'items': [], 'region': 'domestic', 'membership': 'silver', 'coupon': 'SAVE10', 'express': False, 'first_order': False}
        with pytest.raises(ValueError):
            checkout_order(**input_args)

    def test_tc_512(self):
        # Order with zero subtotal
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 0}], 'region': 'domestic', 'membership': 'silver', 'coupon': 'SAVE10', 'express': False, 'first_order': False}
        expected_output = {'lines': 1, 'subtotal': 0.0, 'discount': 0.0, 'payable': 0.0, 'shipping': 12.0, 'total': 12.0, 'total_weight': 0.0, 'free_shipping': False, 'discount_strategy': 'stackable', 'risk_tag': 'NORMAL'}
        assert checkout_order(**input_args) == expected_output
