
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