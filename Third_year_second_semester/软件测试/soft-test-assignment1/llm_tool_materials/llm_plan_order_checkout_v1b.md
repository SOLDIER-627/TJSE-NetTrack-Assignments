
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
        "List with single item at boundary of MAX_QTY_PER_LINE",
        "List with multiple items at boundary of 1/99 for qty",
        "List with negative/zero unit_price or unit_weight",
        "List with non-numeric unit_price or unit_weight"
      ],
      "error_cases": [
        "Empty list input",
        "List with non-dict items",
        "Item with missing required keys",
        "Item with duplicate skus with different prices/weights"
      ],
      "min_cases": 6
    },
    {
      "name": "calculate_subtotal",
      "key_branches": [
        "Valid non-empty items list",
        "Empty items list (should raise ValueError)",
        "Items with zero subtotal",
        "Items with maximum allowed qty",
        "Items with maximum allowed unit_price",
        "Items with maximum allowed unit_weight"
      ],
      "boundary_values": [
        "Items with subtotal just below and above 88 for free shipping",
        "Items with total_weight just below and above 5kg for extra shipping"
      ],
      "error_cases": [
        "Items with invalid types for keys",
        "Items with negative subtotal or weight",
        "Items with non-numeric values"
      ],
      "min_cases": 5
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
        "Coupon with invalid code",
        "Discount stacking",
        "Discount capped at subtotal"
      ],
      "boundary_values": [
        "Subtotal exactly at 100 for SAVE10",
        "Subtotal just below and above 50 for NEWUSER15",
        "Subtotal just below and above 200 for HALF20"
      ],
      "error_cases": [
        "Subtotal below 0",
        "Invalid membership code",
        "Invalid coupon code",
        "NEWUSER15 with non-first_order and subtotal below 50"
      ],
      "min_cases": 6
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
        "Free shipping conditions met",
        "Extra weight charge applied",
        "Invalid region code",
        "Invalid express boolean"
      ],
      "boundary_values": [
        "Total_weight exactly at 5kg",
        "Total_weight just below and above 5kg",
        "Payable amount exactly at 88 for free shipping",
        "Payable amount just below and above 88"
      ],
      "error_cases": [
        "Payable amount below 0",
        "Total_weight below 0",
        "Invalid region code",
        "Invalid express boolean"
      ],
      "min_cases": 6
    },
    {
      "name": "checkout_order",
      "key_branches": [
        "Valid inputs with no exceptions",
        "Invalid items list causing exception",
        "Invalid region causing exception",
        "Invalid membership causing exception",
        "Invalid coupon causing exception",
        "Express with valid inputs",
        "First_order with valid inputs",
        "Free shipping conditions met",
        "High value risk tag",
        "Normal value risk tag"
      ],
      "boundary_values": [
        "Total just below and above 500 for risk tag",
        "Payable amount exactly at 88 for free shipping",
        "Payable amount just below and above 50 for NEWUSER15"
      ],
      "error_cases": [
        "Invalid input types for any parameter",
        "Invalid combinations of inputs causing exceptions",
        "Free shipping not applied when conditions met"
      ],
      "min_cases": 7
    }
  ],
  "quality_gates": [
    "All branches in critical functions must be covered",
    "Boundary value cases must pass",
    "Error cases must raise appropriate exceptions",
    "Final output must match expected format"
  ]
}
```