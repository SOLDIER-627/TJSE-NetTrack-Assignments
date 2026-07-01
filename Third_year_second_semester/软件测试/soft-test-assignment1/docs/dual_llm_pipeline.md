# Dual-LLM Pipeline (Planner + Test Generator)

## Overview

This project supports a two-stage LLM pipeline:

1. LLM-A (`plan-prompt`): reads requirements + module code and creates a module-specific prompt plan.
2. LLM-B (`generate`): reads the planned prompt and generates structured test cases.

Then local tooling converts the output to pytest and executes coverage.

## Commands

```powershell
# Stage A: planner
python llm_pipeline_tool.py plan-prompt `
  --module whitebox_target/order_checkout.py `
  --requirements-file "docs/中等复杂案例-订单结算需求.md" `
  --planner-template llm_tool_materials/templates/plan_prompt_template.md `
  --plan-out llm_tool_materials/llm_plan_order_checkout_v1.md `
  --prompt-out llm_tool_materials/generated_prompt_order_checkout_v3.md `
  --env-file .env `
  --temperature 0.1 `
  --max-tokens 4096 `
  --timeout-seconds 180

# Stage B: test generation
python llm_pipeline_tool.py generate `
  --prompt-in llm_tool_materials/generated_prompt_order_checkout_v3.md `
  --env-file .env `
  --llm-output llm_tool_materials/llm_output_order_checkout_v3.md `
  --temperature 0.1 `
  --max-tokens 8192 `
  --timeout-seconds 300

# Build pytest file
python llm_pipeline_tool.py build-tests `
  --module whitebox_target/order_checkout.py `
  --llm-output llm_tool_materials/llm_output_order_checkout_v3.md `
  --test-out tests/test_order_checkout_llm_v3.py

# Run tests with module-only coverage
python -m pytest tests/test_order_checkout_llm_v3.py -v `
  --cov=whitebox_target.order_checkout `
  --cov-branch `
  --cov-report=term-missing

# V4-Lite metrics (adds condition/path/d-u lite statistics)
python llm_pipeline_tool.py measure-metrics `
  --module whitebox_target/order_checkout.py `
  --test-target tests/test_order_checkout_llm_v3_1.py `
  --metrics-json-out llm_tool_materials/metrics_order_checkout_v4_lite.json `
  --metrics-md-out llm_tool_materials/metrics_order_checkout_v4_lite.md `
  --timeout-seconds 300
```

## Notes

- Planner output is persisted as evidence (`--plan-out`).
- `build-tests` now applies a lightweight input-shape fallback:
  if a case `input` is not a dict and the target function has exactly one parameter,
  it wraps to `{param_name: input}`.
- Normalize expected exceptions to reduce malformed values like `"\"ValueError\""`.
- `measure-metrics` keeps existing flow unchanged and adds five metrics:
  statement, branch, condition-lite, path-lite, d-u-lite.
