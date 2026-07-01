
```json
{
  "module": "whitebox_target.order_checkout",
  "functions": [
    {
      "name": "_round2",
      "analysis": {
        "total_statements": 1,
        "total_branches": 0,
        "control_flow_summary": "Single return statement with rounding operation."
      },
      "test_cases": [
        {
          "id": "TC_001",
          "description": "Test rounding with positive value",
          "input": {"value": 9.9999999},
          "expected_output": 10.0,
          "expected_exception": "null"
        },
        {
          "id": "TC_002",
          "description": "Test rounding with negative value",
          "input": {"value": -9.9999999},
          "expected_output": -10.0,
          "expected_exception": "null"
        },
        {
          "id": "TC_003",
          "description": "Test rounding with zero",
          "input": {"value": 0.0},
          "expected_output": 0.0,
          "expected_exception": "null"
        },
        {
          "id": "TC_004",
          "description": "Test rounding with large number",
          "input": {"value": 123456789.9999999},
          "expected_output": 123456790.0,
          "expected_exception": "null"
        },
        {
          "id": "TC_005",
          "description": "Test rounding with exact integer",
          "input": {"value": 100},
          "expected_output": 100.0,
          "expected_exception": "null"
        },
        {
          "id": "TC_006",
          "description": "Test rounding with very small number",
          "input": {"value": 0.0000001},
          "expected_output": 0.0,
          "expected_exception": "null"
        }
      ]
    },
    {
      "name": "normalize_items",
      "analysis": {
        "total_statements": 12,
        "total_branches": 11,
        "control_flow_summary": "Input validation with multiple if conditions, raises exceptions for invalid inputs, merges items with same sku."
      },
      "test_cases": [
        {
          "id": "TC_101",
          "description": "Valid items input",
          "input": [{"sku": "SKU1", "qty": 1, "unit_price": 10}, {"sku": "SKU1", "qty": 2}],
          "expected_output": [{"sku": "SKU1", "qty": 3, "unit_price": 10.0, "unit_weight": 0.0}],
          "expected_exception": "null"
        },
        {
          "id": "TC_102",
          "description": "Items is not a list",
          "input": "not_a_list",
          "expected_output": null,
          "expected_exception": "\"ValueError\""
        },
        {
          "id": "TC_103",
          "description": "Empty items list",
          "input": [],
          "expected_output": null,
          "expected_exception": "\"ValueError\""
        },
        {
          "id": "TC_104",
          "description": "Item is not a dict",
          "input": ["not_a_dict"],
          "expected_output": null,
          "expected_exception": "\"TypeError\""
        },
        {
          "id": "TC_105",
          "description": "Missing required fields",
          "input": [{"sku": "SKU1"}],
          "expected_output": null,
          "expected_exception": "\"TypeError\""
        },
        {
          "id": "TC_106",
          "description": "Invalid sku (empty after stripping)",
          "input": [{"sku": "   ", "qty": 1, "unit_price": 10}],
          "expected_output": null,
          "expected_exception": "\"ValueError\""
        },
        {
          "id": "TC_107",
          "description": "Invalid qty (zero)",
          "input": [{"sku": "SKU1", "qty": 0, "unit_price": 10}],
          "expected_output": null,
          "expected_exception": "\"ValueError\""
        },
        {
          "id": "TC_108",
          "description": "Invalid qty (negative)",
          "input": [{"sku": "SKU1", "qty": -1, "unit_price": 10}],
          "expected_output": null,
          "expected_exception": "\"ValueError\""
        },
        {
          "id": "TC_109",
          "description": "Invalid unit_price (negative)",
          "input": [{"sku": "SKU1", "qty": 1, "unit_price": -10}],
          "expected_output": null,
          "expected_exception": "\"ValueError\""
        },
        {
          "id": "TC_110",
          "description": "Invalid unit_weight (negative)",
          "input": [{"sku": "SKU1", "qty": 1, "unit_price": 10, "unit_weight": -1}],
          "expected_output": null,
          "expected_exception": "\"ValueError\""
        }
      ]
    },
    {
      "name": "calculate_subtotal",
      "analysis": {
        "total_statements": 7,
        "total_branches": 6,
        "control_flow_summary": "Calls normalize_items, then calculates subtotal and total_weight."
      },
      "test_cases": [
        {
          "id": "TC_201",
          "description": "Valid items with positive prices",
          "input": [{"sku": "SKU1", "qty": 2, "unit_price": 50}],
          "expected_output": (100.0, 0.0, [{"sku": "SKU1", "qty": 2, "unit_price": 50.0, "unit_weight": 0.0}]),
          "expected_exception": "null"
        },
        {
          "id": "TC_202",
          "description": "Items with zero price",
          "input": [{"sku": "SKU1", "qty": 2, "unit_price": 0}],
          "expected_output": (0.0, 0.0, [{"sku": "SKU1", "qty": 2, "unit_price": 0.0, "unit_weight": 0.0}]),
          "expected_exception": "null"
        },
        {
          "id": "TC_203",
          "description": "Items with negative price",
          "input": [{"sku": "SKU1", "qty": 2, "unit_price": -50}],
          "expected_output": null,
          "expected_exception": "\"ValueError\""
        },
        {
          "id": "TC_204",
          "description": "Items with mixed prices",
          "input": [{"sku": "SKU1", "qty": 1, "unit_price": 50}, {"sku": "SKU1", "qty": 1, "unit_price": 60}],
          "expected_output": (110.0, 0.0, [{"sku": "SKU1", "qty": 2, "unit_price": 55.0, "unit_weight": 0.0}]),
          "expected_exception": "null"
        },
        {
          "id": "TC_205",
          "description": "Items with weight",
          "input": [{"sku": "SKU1", "qty": 1, "unit_price": 50, "unit_weight": 1.0}],
          "expected_output": (50.0, 1.0, [{"sku": "SKU1", "qty": 1, "unit_price": 50.0, "unit_weight": 1.0}]),
          "expected_exception": "null"
        },
        {
          "id": "TC_206",
          "description": "Items with negative weight",
          "input": [{"sku": "SKU1", "qty": 1, "unit_price": 50, "unit_weight": -1.0}],
          "expected_output": null,
          "expected_exception": "\"ValueError\""
        }
      ]
    },
    {
      "name": "calculate_discount",
      "analysis": {
        "total_statements": 12,
        "total_branches": 11,
        "control_flow_summary": "Calculates discount based on membership and coupon, with multiple conditions and exception handling."
      },
      "test_cases": [
        {
          "id": "TC_301",
          "description": "No discount",
          "input": {"subtotal": 50, "membership": "none", "coupon": "NO_DISCOUNT"},
          "expected_output": (0.0, "stackable"),
          "expected_exception": "null"
        },
        {
          "id": "TC_302",
          "description": "Silver membership discount",
          "input": {"subtotal": 100, "membership": "silver"},
          "expected_output": (5.0, "stackable"),
          "expected_exception": "null"
        },
        {
          "id": "TC_303",
          "description": "Gold membership discount",
          "input": {"subtotal": 150, "membership": "gold"},
          "expected_output": (15.0, "stackable"),
          "expected_exception": "null"
        },
        {
          "id": "TC_304",
          "description": "VIP membership discount",
          "input": {"subtotal": 200, "membership": "vip"},
          "expected_output": (30.0, "stackable"),
          "expected_exception": "null"
        },
        {
          "id": "TC_305",
          "description": "SAVE10 coupon",
          "input": {"subtotal": 50, "coupon": "SAVE10"},
          "expected_output": (0.0, "stackable"),
          "expected_exception": "null"
        },
        {
          "id": "TC_306",
          "description": "SAVE10 coupon with subtotal >= 100",
          "input": {"subtotal": 100, "coupon": "SAVE10"},
          "expected_output": (10.0, "stackable"),
          "expected_exception": "null"
        },
        {
          "id": "TC_307",
          "description": "NEWUSER15 coupon with first_order",
          "input": {"subtotal": 50, "coupon": "NEWUSER15", "first_order": true},
          "expected_output": (7.5, "better_of_membership_or_newuser"),
          "expected_exception": "null"
        },
        {
          "id": "TC_308",
          "description": "NEWUSER15 coupon without first_order",
          "input": {"subtotal": 50, "coupon": "NEWUSER15", "first_order": false},
          "expected_output": (0.0, "stackable"),
          "expected_exception": "null"
        },
        {
          "id": "TC_309",
          "description": "HALF20 coupon with subtotal >= 200",
          "input": {"subtotal": 200, "coupon": "HALF20"},
          "expected_output": (20.0, "stackable"),
          "expected_exception": "null"
        },
        {
          "id": "TC_310",
          "description": "HALF20 coupon with subtotal < 200",
          "input": {"subtotal": 150, "coupon": "HALF20"},
          "expected_output": (7.5, "stackable"),
          "expected_exception": "null"
        },
        {
          "id": "TC_311",
          "description": "FREESHIP coupon",
          "input": {"subtotal": 50, "coupon": "FREESHIP"},
          "expected_output": (0.0, "stackable"),
          "expected_exception": "null"
        },
        {
          "id": "TC_312",
          "description": "Invalid coupon",
          "input": {"subtotal": 50, "coupon": "INVALID"},
          "expected_output": null,
          "expected_exception": "\"ValueError\""
        }
      ]
    },
    {
      "name": "calculate_shipping",
      "analysis": {
        "total_statements": 12,
        "total_branches": 11,
        "control_flow_summary": "Calculates shipping cost based on region, express, weight, and payable amount."
      },
      "test_cases": [
        {
          "id": "TC_401",
          "description": "Local region without express",
          "input": {"payable_amount": 50, "total_weight": 3, "region": "local"},
          "expected_output": (8.0, false),
          "expected_exception": "null"
        },
        {
          "id": "TC_402",
          "description": "Domestic region with express",
          "input": {"payable_amount": 50, "total_weight": 3, "region": "domestic", "express": true},
          "expected_output": (22.0, false),
          "expected_exception": "null"
        },
        {
          "id": "TC_403",
          "description": "Remote region with weight > 5kg",
          "input": {"payable_amount": 50, "total_weight": 6, "region": "remote"},
          "expected_output": (32.0, false),
          "expected_exception": "null"
        },
        {
          "id": "TC_404",
          "description": "Local region with weight > 5kg",
          "input": {"payable_amount": 50, "total_weight": 6, "region": "local"},
          "expected_output": (10.0, false),
          "expected_exception": "null"
        },
        {
          "id": "TC_405",
          "description": "Domestic region with weight > 5kg",
          "input": {"payable_amount": 50, "total_weight": 6, "region": "domestic"},
          "expected_output": (14.0, false),
          "expected_exception": "null"
        },
        {
          "id": "TC_406",
          "description": "Local region with payable >= 88",
          "input": {"payable_amount": 88, "total_weight": 3, "region": "local"},
          "expected_output": (0.0, true),
          "expected_exception": "null"
        },
        {
          "id": "TC_407",
          "description": "Domestic region with payable >= 88",
          "input": {"payable_amount": 88, "total_weight": 3, "region": "domestic"},
          "expected_output": (0.0, true),
          "expected_exception": "null"
        },
        {
          "id": "TC_408",
          "description": "Remote region with payable >= 88",
          "input": {"payable_amount": 88, "total_weight": 3, "region": "remote"},
          "expected_output": (20.0, false),
          "expected_exception": "null"
        },
        {
          "id": "TC_409",
          "description": "FREESHIP coupon with payable >= 50",
          "input": {"payable_amount": 50, "total_weight": 3, "region": "domestic", "coupon": "FREESHIP"},
          "expected_output": (0.0, true),
          "expected_exception": "null"
        },
        {
          "id": "TC_410",
          "description": "Express with weight > 5kg",
          "input": {"payable_amount": 50, "total_weight": 6, "region": "domestic", "express": true},
          "expected_output": (32.0, false),
          "expected_exception": "null"
        },
        {
          "id": "TC_411",
          "description": "Invalid region",
          "input": {"payable_amount": 50, "total_weight": 3, "region": "invalid"},
          "expected_output": null,
          "expected_exception": "\"ValueError\""
        },
        {
          "id": "TC_412",
          "description": "Total weight <= 5kg with express",
          "input": {"payable_amount": 50, "total_weight": 5, "region": "domestic", "express": true},
          "expected_output": (22.0, false),
          "expected_exception": "null"
        }
      ]
    },
    {
      "name": "checkout_order",
      "analysis": {
        "total_statements": 15,
        "total_branches": 14,
        "control_flow_summary": "Combines all calculations: subtotal, discount, shipping, and final total."
      },
      "test_cases": [
        {
          "id": "TC_501",
          "description": "Basic order",
          "input": {
            "items": [{"sku": "SKU1", "qty": 1, "unit_price": 50}],
            "region": "domestic",
            "membership": "silver",
            "coupon": "SAVE10",
            "express": false,
            "first_order": false
          },
          "expected_output": {
            "lines": 1,
            "subtotal": 50.0,
            "discount": 10.0,
            "payable": 40.0,
            "shipping": 12.0,
            "total": 52.0,
            "total_weight": 0.0,
            "free_shipping": false,
            "discount_strategy": "stackable",
            "risk_tag": "NORMAL"
          },
          "expected_exception": "null"
        },
        {
          "id": "TC_502",
          "description": "Order with weight > 5kg",
          "input": {
            "items": [{"sku": "SKU1", "qty": 1, "unit_price": 50, "unit_weight": 6}],
            "region": "domestic",
            "membership": "silver",
            "coupon": "SAVE10",
            "express": false,
            "first_order": false
          },
          "expected_output": {
            "lines": 1,
            "subtotal": 50.0,
            "discount": 10.0,
            "payable": 40.0,
            "shipping": 14.0,
            "total": 54.0,
            "total_weight": 6.0,
            "free_shipping": false,
            "discount_strategy": "stackable",
            "risk_tag": "NORMAL"
          },
          "expected_exception": "null"
        },
        {
          "id": "TC_503",
          "description": "Order with express",
          "input": {
            "items": [{"sku": "SKU1", "qty": 1, "unit_price": 50}],
            "region": "domestic",
            "membership": "silver",
            "coupon": "SAVE10",
            "express": true,
            "first_order": false
          },
          "expected_output": {
            "lines": 1,
            "subtotal": 50.0,
            "discount": 10.0,
            "payable": 40.0,
            "shipping": 22.0,
            "total": 62.0,
            "total_weight": 0.0,
            "free_shipping": false,
            "discount_strategy": "stackable",
            "risk_tag": "NORMAL"
          },
          "expected_exception": "null"
        },
        {
          "id": "TC_504",
          "description": "Order with first_order and NEWUSER15",
          "input": {
            "items": [{"sku": "SKU1", "qty": 1, "unit_price": 50}],
            "region": "domestic",
            "membership": "silver",
            "coupon": "NEWUSER15",
            "express": false,
            "first_order": true
          },
          "expected_output": {
            "lines": 1,
            "subtotal": 50.0,
            "discount": 7.5,
            "payable": 42.5,
            "shipping": 12.0,
            "total": 54.5,
            "total_weight": 0.0,
            "free_shipping": false,
            "discount_strategy": "better_of_membership_or_newuser",
            "risk_tag": "NORMAL"
          },
          "expected_exception": "null"
        },
        {
          "id": "TC_505",
          "description": "Order with FREESHIP coupon",
          "input": {
            "items": [{"sku": "SKU1", "qty": 1, "unit_price": 50}],
            "region": "domestic",
            "membership": "silver",
            "coupon": "FREESHIP",
            "express": false,
            "first_order": false
          },
          "expected_output": {
            "lines": 1,
            "subtotal": 50.0,
            "discount": 10.0,
            "payable": 40.0,
            "shipping": 0.0,
            "total": 40.0,
            "total_weight": 0.0,
            "free_shipping": true,
            "discount_strategy": "stackable",
            "risk_tag": "NORMAL"
          },
          "expected_exception": "null"
        },
        {
          "id": "TC_506",
          "description": "Order with total >= 500",
          "input": {
            "items": [{"sku": "SKU1", "qty": 10, "unit_price": 50}],
            "region": "domestic",
            "membership": "silver",
            "coupon": "SAVE10",
            "express": false,
            "first_order": false
          },
          "expected_output": {
            "lines": 1,
            "subtotal": 500.0,
            "discount": 10.0,
            "payable": 490.0,
            "shipping": 12.0,
            "total": 502.0,
            "total_weight": 0.0,
            "free_shipping": false,
            "discount_strategy": "stackable",
            "risk_tag": "HIGH_VALUE"
          },
          "expected_exception": "null"
        },
        {
          "id": "TC_507",
          "description": "Order with total < 500",
          "input": {
            "items": [{"sku": "SKU1", "qty": 10, "unit_price": 49.9}],
            "region": "domestic",
            "membership": "silver",
            "coupon": "SAVE10",
            "express": false,
            "first_order": false
          },
          "expected_output": {
            "lines": 1,
            "subtotal": 499.0,
            "discount": 10.0,
            "payable": 489.0,
            "shipping": 12.0,
            "total": 501.0,
            "total_weight": 0.0,
            "free_shipping": false,
            "discount_strategy": "stackable",
            "risk_tag": "NORMAL"
          },
          "expected_exception": "null"
        },
        {
          "id": "TC_508",
          "description": "Order with invalid items",
          "input": {
            "items": [{"sku": "SKU1", "qty": 1, "unit_price": 50, "unit_weight": -1}],
            "region": "domestic",
            "membership": "silver",
            "coupon": "SAVE10",
            "express": false,
            "first_order": false
          },
          "expected_output": null,
          "expected_exception": "\"ValueError\""
        },
        {
          "id": "TC_509",
          "description": "Order with invalid region",
          "input": {
            "items": [{"sku": "SKU1", "qty": 1, "unit_price": 50}],
            "region": "invalid",
            "membership": "silver",
            "coupon": "SAVE10",
            "express": false,
            "first_order": false
          },
          "expected_output": null,
          "expected_exception": "\"ValueError\""
        },
        {
          "id": "TC_510",
          "description": "Order with invalid coupon",
          "input": {
            "items": [{"sku": "SKU1", "qty": 1, "unit_price": 50}],
            "region": "domestic",
            "membership": "silver",
            "coupon": "INVALID",
            "express": false,
            "first_order": false
          },
          "expected_output": null,
          "expected_exception": "\"ValueError\""
        },
        {
          "id": "TC_511",
          "description": "Order with empty items",
          "input": {
            "items": [],
            "region": "domestic",
            "membership": "silver",
            "coupon": "SAVE10",
            "express": false,
            "first_order": false
          },
          "expected_output": null,
          "expected_exception": "\"ValueError\""
        },
        {
          "id": "TC_512",
          "description": "Order with zero subtotal",
          "input": {
            "items": [{"sku": "SKU1", "qty": 1, "unit_price": 0}],
            "region": "domestic",
            "membership": "silver",
            "coupon": "SAVE10",
            "express": false,
            "first_order": false
          },
          "expected_output": {
            "lines": 1,
            "subtotal": 0.0,
            "discount": 0.0,
            "payable": 0.0,
            "shipping": 12.0,
            "total": 12.0,
            "total_weight": 0.0,
            "free_shipping": false,
            "discount_strategy": "stackable",
            "risk_tag": "NORMAL"
          },
          "expected_exception": "null"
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