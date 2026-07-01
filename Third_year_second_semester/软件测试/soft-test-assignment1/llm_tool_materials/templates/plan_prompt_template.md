You are a senior test architect. Your task is to produce a module-specific
prompt (for another LLM) that generates white-box tests.

Return ONE JSON object inside a ```json fenced block with this schema:
{
  "module": "<module_import_path>",
  "planner_version": "v1",
  "focus_functions": ["<function_name>"],
  "coverage_goals": {
    "statement": "<target>",
    "branch": "<target>",
    "condition": "<target or rationale>",
    "path": "<target or rationale>",
    "du": "<target or rationale>"
  },
  "input_contract": {
    "input_must_be_dict": true,
    "expected_exception_allowed": [null, "ValueError", "TypeError", "Exception"]
  },
  "global_constraints": [
    "<constraint>"
  ],
  "function_plans": [
    {
      "name": "<function_name>",
      "key_branches": ["<branch summary>"],
      "boundary_values": ["<boundary summary>"],
      "error_cases": ["<error summary>"],
      "min_cases": <int>
    }
  ],
  "quality_gates": [
    "<gate>"
  ]
}

Constraints:
- Output strictly one fenced JSON block only.
- Keep object concise and implementation-oriented.
- Do not output test code here.
- Keep min_cases realistic to avoid truncation (normally 4~10 per function).

Target module path: {{MODULE_PATH}}
Suggested import path: {{MODULE_IMPORT_PATH}}
Language: {{LANGUAGE}}
Coverage target: {{COVERAGE_TARGET}}

System requirements / specification:
{{REQUIREMENTS_TEXT}}

Module code:
```{{LANGUAGE}}
{{CODE_SNIPPET}}
```
