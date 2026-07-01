
```json
{
  "module": "whitebox_target.order_checkout",
  "planner_version": "v1",
  "focus_functions": [
    "normalize_items",
    "calculate_subtotal",
    "calculate_discount",
    "calculate_shipping",
    "checkout_order"
  ],
  "coverage_goals": {
    "statement": "100%",
    "branch": "100%",
    "condition": "critical paths",
    "path": "all",
    "du": "100%"
  },
  "input_contract": {
    "input_must_be_dict": true,
    "expected_exception_allowed": ["ValueError", "TypeError", "Exception"]
  },
  "global_constraints": [
    "All numeric inputs must be non-negative",
    "Discounts cannot exceed subtotal",
    "Final total must be non-negative"
  ],
  "function_plans": [
    {
      "name": "normalize_items",
      "key_branches": [
        "Valid non-empty list with valid items",
        "Empty list input",
        "Invalid list type input",
        "Item with invalid sku type",
        "Item with empty sku",
        "Item with invalid qty type",
        "Item with invalid unit_price type",
        "Item with invalid unit_weight type",
        "Item with negative values",
        "Item with merged quantities exceeding MAX_QTY_PER_LINE"
      ],
      "boundary_values": [
        "List with single item at boundary values for qty/unit_price/unit_weight",
        "List with multiple items at boundary values for qty",
        "List with different unit_prices for same sku"
      ],
      "error_cases": [
        "Empty list input",
        "List with invalid item types",
        "List with negative numeric values",
        "List with same sku but different unit_prices"
      ],
      "min_cases": 6
    },
    {
      "name": "calculate_subtotal",
      "key_branches": [
        "Valid non-empty items list",
        "Empty items list",
        "Items with zero subtotal",
        "Items with maximum qty",
        "Items with maximum unit_price",
        "Items with maximum unit_weight"
      ],
      "boundary_values": [
        "Items with subtotal just below and above 0",
        "Items with subtotal just below and above 88 (free shipping threshold)",
        "Items with total_weight just below and above 5kg (free shipping threshold)"
      ],
      "error_cases": [
        "Items with invalid numeric types",
        "Items with negative numeric values",
        "Items with invalid item structure"
      ],
      "min_cases": 6
    },
    {
      "name": "calculate_discount",
      "key_branches": [
        "No discount applied",
        "Membership discount applied",
        "Coupon discount applied",
        "NEWUSER15 with first_order",
        "NEWUSER15 without first_order",
        "HALF20 with subtotal below 200",
        "HALF20 with subtotal above 200",
        "Coupon and membership discount stacked",
        "NEWUSER15 and membership discount not stacked",
        "FREESHIP applied",
        "FREESHIP not applied"
      ],
      "boundary_values": [
        "Subtotal just below and above 100 (SAVE10 threshold)",
        "Subtotal just below and above 50 (NEWUSER15 threshold)",
        "Subtotal just below and above 200 (HALF20 threshold)"
      ],
      "error_cases": [
        "Subtotal below 0",
        "Invalid membership type",
        "Invalid coupon type",
        "NEWUSER15 with non-first order and subtotal below 50"
      ],
      "min_cases": 8
    },
    {
      "name": "calculate_shipping",
      "key_branches": [
        "Local region without express",
        "Domestic region without express",
        "Remote region without express",
        "Local region with express",
        "Domestic region with express",
        "Remote region with express",
        "Free shipping applied",
        "Free shipping not applied"
      ],
      "boundary_values": [
        "Total_weight just below and above 5kg",
        "Payable amount just below and above 88 (free shipping threshold)",
        "Payable amount just below and above 50 (FREESHIP threshold)"
      ],
      "error_cases": [
        "Payable amount below 0",
        "Total_weight below 0",
        "Invalid region type",
        "Express with free shipping already applied"
      ],
      "min_cases": 8
    },
    {
      "name": "checkout_order",
      "key_branches": [
        "Valid input with no discount or shipping",
        "Valid input with membership discount",
        "Valid input with coupon discount",
        "Valid input with NEWUSER15 discount",
        "Valid input with HALF20 discount",
        "Valid input with FREESHIP",
        "Valid input with express shipping",
        "Valid input with total_weight above 5kg",
        "Valid input with total >= 500 (HIGH_VALUE)",
        "Valid input with total < 500 (NORMAL)"
      ],
      "boundary_values": [
        "Subtotal just below and above 88 (free shipping threshold)",
        "Subtotal just below and above 100 (SAVE10 threshold)",
        "Subtotal just below and above 50 (NEWUSER15 threshold)",
        "Subtotal just below and above 200 (HALF20 threshold)",
        "Total_weight just below and above 5kg"
      ],
      "error_cases": [
        "Invalid input types",
        "Invalid discount or shipping calculation",
        "Invalid risk_tag assignment"
      ],
      "min_cases": 10
    }
  ],
  "quality_gates": [
    "All branches must be covered",
    "All critical conditions must be tested",
    "Error cases must be covered",
    "Boundary values must be tested"
  ]
}
```