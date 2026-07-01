
```json
{
  "module": "whitebox_target.order_checkout",
  "functions": [
    {
      "name": "normalize_items",
      "analysis": {
        "total_statements": 15,
        "total_branches": 10,
        "control_flow_summary": "Function validates and merges items based on SKU. Handles multiple branches for input validation and merging logic."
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
          "input": {"items": [{"sku": "SKU1", "qty": 50, "unit_price": 10, "unit_weight": 1.0}, {"sku": "SKU1", "qty": 50, "unit_price": 10, "unit_weight": 1.0}]},
          "expected_output": [{"sku": "SKU1", "qty": 100, "unit_price": 10.0, "unit_weight": 1.0}],
          "expected_exception": null
        }
      ]
    },
    {
      "name": "calculate_subtotal",
      "analysis": {
        "total_statements": 7,
        "total_branches": 5,
        "control_flow_summary": "Function calculates subtotal and total weight from normalized items. Handles branches for empty list and item processing."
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
          "description": "Empty items list",
          "input": {"items": []},
          "expected_output": (0.0, 0.0, []),
          "expected_exception": null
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
          "description": "Items with maximum qty",
          "input": {"items": [{"sku": "SKU1", "qty": 99, "unit_price": 10, "unit_weight": 1.0}]},
          "expected_output": (990.0, 99.0, [{"sku": "SKU1", "qty": 99, "unit_price": 10.0, "unit_weight": 1.0}]),
          "expected_exception": null
        },
        {
          "id": "TC_015",
          "description": "Items with maximum unit_price",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 999999, "unit_weight": 1.0}]},
          "expected_output": (999999.0, 1.0, [{"sku": "SKU1", "qty": 1, "unit_price": 999999.0, "unit_weight": 1.0}]),
          "expected_exception": null
        },
        {
          "id": "TC_016",
          "description": "Items with maximum unit_weight",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 10, "unit_weight": 999999}]},
          "expected_output": (10.0, 999999.0, [{"sku": "SKU1", "qty": 1, "unit_price": 10.0, "unit_weight": 999999.0}]),
          "expected_exception": null
        },
        {
          "id": "TC_017",
          "description": "Items with invalid numeric types",
          "input": {"items": [{"sku": "SKU1", "qty": "1", "unit_price": 10, "unit_weight": 1.0}]},
          "expected_output": null,
          "expected_exception": "TypeError"
        }
      ]
    },
    {
      "name": "calculate_discount",
      "analysis": {
        "total_statements": 18,
        "total_branches": 10,
        "control_flow_summary": "Function calculates discount based on membership and coupon. Handles multiple branches for discount rules and stacking."
      },
      "test_cases": [
        {
          "id": "TC_018",
          "description": "No discount applied",
          "input": {"subtotal": 50, "membership": "none", "coupon": None},
          "expected_output": (0.0, "stackable"),
          "expected_exception": null
        },
        {
          "id": "TC_019",
          "description": "Membership discount applied",
          "input": {"subtotal": 50, "membership": "silver", "coupon": None},
          "expected_output": (2.5, "stackable"),
          "expected_exception": null
        },
        {
          "id": "TC_020",
          "description": "Coupon discount applied",
          "input": {"subtotal": 50, "membership": "none", "coupon": "SAVE10"},
          "expected_output": (10.0, "stackable"),
          "expected_exception": null
        },
        {
          "id": "TC_021",
          "description": "NEWUSER15 with first_order",
          "input": {"subtotal": 50, "membership": "none", "coupon": "NEWUSER15", "first_order": true},
          "expected_output": (7.5, "better_of_membership_or_newuser"),
          "expected_exception": null
        },
        {
          "id": "TC_022",
          "description": "NEWUSER15 without first_order",
          "input": {"subtotal": 50, "membership": "none", "coupon": "NEWUSER15", "first_order": false},
          "expected_output": (0.0, "stackable"),
          "expected_exception": null
        },
        {
          "id": "TC_023",
          "description": "HALF20 with subtotal below 200",
          "input": {"subtotal": 150, "membership": "none", "coupon": "HALF20"},
          "expected_output": (0.0, "stackable"),
          "expected_exception": null
        },
        {
          "id": "TC_024",
          "description": "HALF20 with subtotal above 200",
          "input": {"subtotal": 250, "membership": "none", "coupon": "HALF20"},
          "expected_output": (20.0, "stackable"),
          "expected_exception": null
        },
        {
          "id": "TC_025",
          "description": "Coupon and membership discount stacked",
          "input": {"subtotal": 150, "membership": "silver", "coupon": "SAVE10"},
          "expected_output": (12.5, "stackable"),
          "expected_exception": null
        },
        {
          "id": "TC_026",
          "description": "NEWUSER15 and membership discount not stacked",
          "input": {"subtotal": 50, "membership": "silver", "coupon": "NEWUSER15", "first_order": true},
          "expected_output": (2.5, "better_of_membership_or_newuser"),
          "expected_exception": null
        },
        {
          "id": "TC_027",
          "description": "FREESHIP applied",
          "input": {"subtotal": 50, "membership": "none", "coupon": "FREESHIP", "first_order": false},
          "expected_output": (0.0, "stackable"),
          "expected_exception": null
        },
        {
          "id": "TC_028",
          "description": "FREESHIP not applied",
          "input": {"subtotal": 50, "membership": "none", "coupon": "FREESHIP", "first_order": false},
          "expected_output": (0.0, "stackable"),
          "expected_exception": null
        }
      ]
    },
    {
      "name": "calculate_shipping",
      "analysis": {
        "total_statements": 12,
        "total_branches": 8,
        "control_flow_summary": "Function calculates shipping cost based on region, express, and weight. Handles branches for free shipping conditions."
      },
      "test_cases": [
        {
          "id": "TC_029",
          "description": "Local region without express",
          "input": {"payable_amount": 50, "total_weight": 5.0, "region": "local"},
          "expected_output": (8.0, false),
          "expected_exception": null
        },
        {
          "id": "TC_030",
          "description": "Domestic region without express",
          "input": {"payable_amount": 50, "total_weight": 5.0, "region": "domestic"},
          "expected_output": (12.0, false),
          "expected_exception": null
        },
        {
          "id": "TC_031",
          "description": "Remote region without express",
          "input": {"payable_amount": 50, "total_weight": 5.0, "region": "remote"},
          "expected_output": (20.0, false),
          "expected_exception": null
        },
        {
          "id": "TC_032",
          "description": "Local region with express",
          "input": {"payable_amount": 50, "total_weight": 5.0, "region": "local", "express": true},
          "expected_output": (18.0, false),
          "expected_exception": null
        },
        {
          "id": "TC_033",
          "description": "Domestic region with express",
          "input": {"payable_amount": 50, "total_weight": 5.0, "region": "domestic", "express": true},
          "expected_output": (22.0, false),
          "expected_exception": null
        },
        {
          "id": "TC_034",
          "description": "Remote region with express",
          "input": {"payable_amount": 50, "total_weight": 5.0, "region": "remote", "express": true},
          "expected_output": (30.0, false),
          "expected_exception": null
        },
        {
          "id": "TC_035",
          "description": "Free shipping applied",
          "input": {"payable_amount": 88, "total_weight": 5.0, "region": "local", "coupon": "FREESHIP"},
          "expected_output": (0.0, true),
          "expected_exception": null
        },
        {
          "id": "TC_036",
          "description": "Free shipping not applied",
          "input": {"payable_amount": 50, "total_weight": 5.0, "region": "local", "coupon": "FREESHIP"},
          "expected_output": (8.0, false),
          "expected_exception": null
        },
        {
          "id": "TC_037",
          "description": "Total_weight just below and above 5kg",
          "input": {"payable_amount": 50, "total_weight": 4.9, "region": "local"},
          "expected_output": (8.0, false),
          "expected_exception": null
        },
        {
          "id": "TC_038",
          "description": "Payable amount just below and above 88 (free shipping threshold)",
          "input": {"payable_amount": 87.99, "total_weight": 5.0, "region": "local"},
          "expected_output": (8.0, false),
          "expected_exception": null
        },
        {
          "id": "TC_039",
          "description": "Payable amount just below and above 50 (FREESHIP threshold)",
          "input": {"payable_amount": 49.99, "total_weight": 5.0, "region": "local", "coupon": "FREESHIP"},
          "expected_output": (8.0, false),
          "expected_exception": null
        },
        {
          "id": "TC_040",
          "description": "Payable amount below 0",
          "input": {"payable_amount": -1.0, "total_weight": 5.0, "region": "local"},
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
        "control_flow_summary": "Function integrates all calculations and determines final order details. Handles multiple branches for discounts, shipping, and risk tagging."
      },
      "test_cases": [
        {
          "id": "TC_041",
          "description": "Valid input with no discount or shipping",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 10, "unit_weight": 1.0}], "region": "local", "membership": "none", "coupon": None, "express": false, "first_order": false},
          "expected_output": {"lines": 1, "subtotal": 10.0, "discount": 0.0, "payable": 10.0, "shipping": 8.0, "total": 18.0, "total_weight": 1.0, "free_shipping": false, "discount_strategy": "stackable", "risk_tag": "NORMAL"},
          "expected_exception": null
        },
        {
          "id": "TC_042",
          "description": "Valid input with membership discount",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 10, "unit_weight": 1.0}], "region": "local", "membership": "silver", "coupon": None, "express": false, "first_order": false},
          "expected_output": {"lines": 1, "subtotal": 10.0, "discount": 0.5, "payable": 9.5, "shipping": 8.0, "total": 17.5, "total_weight": 1.0, "free_shipping": false, "discount_strategy": "stackable", "risk_tag": "NORMAL"},
          "expected_exception": null
        },
        {
          "id": "TC_043",
          "description": "Valid input with coupon discount",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 10, "unit_weight": 1.0}], "region": "local", "membership": "none", "coupon": "SAVE10", "express": false, "first_order": false},
          "expected_output": {"lines": 1, "subtotal": 10.0, "discount": 10.0, "payable": 0.0, "shipping": 8.0, "total": 8.0, "total_weight": 1.0, "free_shipping": false, "discount_strategy": "stackable", "risk_tag": "NORMAL"},
          "expected_exception": null
        },
        {
          "id": "TC_044",
          "description": "Valid input with NEWUSER15 discount",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 10, "unit_weight": 1.0}], "region": "local", "membership": "none", "coupon": "NEWUSER15", "express": false, "first_order": true},
          "expected_output": {"lines": 1, "subtotal": 10.0, "discount": 1.5, "payable": 8.5, "shipping": 8.0, "total": 16.5, "total_weight": 1.0, "free_shipping": false, "discount_strategy": "better_of_membership_or_newuser", "risk_tag": "NORMAL"},
          "expected_exception": null
        },
        {
          "id": "TC_045",
          "description": "Valid input with HALF20 discount",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 250, "unit_weight": 1.0}], "region": "local", "membership": "none", "coupon": "HALF20", "express": false, "first_order": false},
          "expected_output": {"lines": 1, "subtotal": 250.0, "discount": 20.0, "payable": 230.0, "shipping": 8.0, "total": 238.0, "total_weight": 1.0, "free_shipping": false, "discount_strategy": "stackable", "risk_tag": "NORMAL"},
          "expected_exception": null
        },
        {
          "id": "TC_046",
          "description": "Valid input with FREESHIP",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 50, "unit_weight": 1.0}], "region": "local", "membership": "none", "coupon": "FREESHIP", "express": false, "first_order": false},
          "expected_output": {"lines": 1, "subtotal": 50.0, "discount": 0.0, "payable": 50.0, "shipping": 0.0, "total": 50.0, "total_weight": 1.0, "free_shipping": true, "discount_strategy": "stackable", "risk_tag": "NORMAL"},
          "expected_exception": null
        },
        {
          "id": "TC_047",
          "description": "Valid input with express shipping",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 10, "unit_weight": 1.0}], "region": "local", "membership": "none", "coupon": None, "express": true, "first_order": false},
          "expected_output": {"lines": 1, "subtotal": 10.0, "discount": 0.0, "payable": 10.0, "shipping": 18.0, "total": 28.0, "total_weight": 1.0, "free_shipping": false, "discount_strategy": "stackable", "risk_tag": "NORMAL"},
          "expected_exception": null
        },
        {
          "id": "TC_048",
          "description": "Valid input with total_weight above 5kg",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 10, "unit_weight": 6.0}], "region": "local", "membership": "none", "coupon": None, "express": false, "first_order": false},
          "expected_output": {"lines": 1, "subtotal": 10.0, "discount": 0.0, "payable": 10.0, "shipping": 10.0, "total": 20.0, "total_weight": 6.0, "free_shipping": false, "discount_strategy": "stackable", "risk_tag": "NORMAL"},
          "expected_exception": null
        },
        {
          "id": "TC_049",
          "description": "Valid input with total >= 500 (HIGH_VALUE)",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 250, "unit_weight": 1.0}], "region": "local", "membership": "none", "coupon": None, "express": false, "first_order": false},
          "expected_output": {"lines": 1, "subtotal": 250.0, "discount": 0.0, "payable": 250.0, "shipping": 8.0, "total": 258.0, "total_weight": 1.0, "free_shipping": false, "discount_strategy": "stackable", "risk_tag": "HIGH_VALUE"},
          "expected_exception": null
        },
        {
          "id": "TC_050",
          "description": "Valid input with total < 500 (NORMAL)",
          "input": {"items": [{"sku": "SKU1", "qty": 1, "unit_price": 10, "unit_weight": 1.0}], "region": "local", "membership": "none", "coupon": None, "express": false, "first_order": false},
          "expected_output": {"lines": 1, "subtotal": 10.0, "discount": 0.0, "payable": 10. `