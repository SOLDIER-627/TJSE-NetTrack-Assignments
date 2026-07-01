"""Auto-generated tests by llm_pipeline_tool.py."""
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
        with pytest.raises(TypeError):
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
        expected_output = [{'sku': 'SKU1', 'qty': 100, 'unit_price': 10.0, 'unit_weight': 1.0}]
        assert normalize_items(**input_args) == expected_output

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
        expected_output = (10.0, 'stackable')
        assert calculate_discount(**input_args) == expected_output

    def test_tc_019(self):
        # NEWUSER15 with first_order
        input_args = {'subtotal': 50, 'membership': 'none', 'coupon': 'NEWUSER15', 'first_order': True}
        expected_output = (7.5, 'better_of_membership_or_newuser')
        assert calculate_discount(**input_args) == expected_output

    def test_tc_020(self):
        # NEWUSER15 without first_order
        input_args = {'subtotal': 50, 'membership': 'none', 'coupon': 'NEWUSER15', 'first_order': False}
        expected_output = (0.0, 'stackable')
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
        expected_output = (12.5, 'stackable')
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
        expected_output = {'lines': 1, 'subtotal': 10.0, 'discount': 2.5, 'payable': 7.5, 'shipping': 8.0, 'total': 15.5, 'total_weight': 1.0, 'free_shipping': False, 'discount_strategy': 'stackable', 'risk_tag': 'NORMAL'}
        assert checkout_order(**input_args) == expected_output

    def test_tc_035(self):
        # Invalid items list causing exception
        input_args = {'items': 'not a list', 'region': 'local'}
        with pytest.raises(TypeError):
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
        expected_output = {'lines': 1, 'subtotal': 10.0, 'discount': 2.5, 'payable': 7.5, 'shipping': 18.0, 'total': 25.5, 'total_weight': 1.0, 'free_shipping': False, 'discount_strategy': 'stackable', 'risk_tag': 'NORMAL'}
        assert checkout_order(**input_args) == expected_output

    def test_tc_040(self):
        # First_order with valid inputs
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 10, 'unit_weight': 1.0}], 'region': 'local', 'membership': 'silver', 'coupon': 'NEWUSER15', 'first_order': True}
        expected_output = {'lines': 1, 'subtotal': 10.0, 'discount': 7.5, 'payable': 2.5, 'shipping': 8.0, 'total': 10.5, 'total_weight': 1.0, 'free_shipping': False, 'discount_strategy': 'better_of_membership_or_newuser', 'risk_tag': 'NORMAL'}
        assert checkout_order(**input_args) == expected_output

    def test_tc_041(self):
        # Free shipping conditions met
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 10, 'unit_weight': 1.0}], 'region': 'local', 'membership': 'silver', 'coupon': 'FREESHIP', 'first_order': False}
        expected_output = {'lines': 1, 'subtotal': 10.0, 'discount': 0.0, 'payable': 10.0, 'shipping': 0.0, 'total': 10.0, 'total_weight': 1.0, 'free_shipping': True, 'discount_strategy': 'stackable', 'risk_tag': 'NORMAL'}
        assert checkout_order(**input_args) == expected_output

    def test_tc_042(self):
        # High value risk tag
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 500, 'unit_weight': 1.0}], 'region': 'local', 'membership': 'silver', 'coupon': 'SAVE10'}
        expected_output = {'lines': 1, 'subtotal': 500.0, 'discount': 25.0, 'payable': 475.0, 'shipping': 8.0, 'total': 483.0, 'total_weight': 1.0, 'free_shipping': False, 'discount_strategy': 'stackable', 'risk_tag': 'HIGH_VALUE'}
        assert checkout_order(**input_args) == expected_output

    def test_tc_043(self):
        # Normal value risk tag
        input_args = {'items': [{'sku': 'SKU1', 'qty': 1, 'unit_price': 499, 'unit_weight': 1.0}], 'region': 'local', 'membership': 'silver', 'coupon': 'SAVE10'}
        expected_output = {'lines': 1, 'subtotal': 499.0, 'discount': 24.95, 'payable': 474.05, 'shipping': 8.0, 'total': 482.05, 'total_weight': 1.0, 'free_shipping': False, 'discount_strategy': 'stackable', 'risk_tag': 'NORMAL'}
        assert checkout_order(**input_args) == expected_output
