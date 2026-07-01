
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