#!/usr/bin/env python3
"""
Minimal runnable prototype for an AI white-box testing pipeline.

Main subcommands:
1) prepare      - render a test-generation prompt from code + requirements
2) plan-prompt  - use LLM-A to produce a module-specific test plan prompt
3) generate     - call LLM-B to generate raw test cases from a prompt file
4) build-tests  - parse LLM markdown/json output and generate pytest tests
5) run          - run prepare + build-tests (+ optional LLM / pytest)

The design keeps dependencies in Python standard library only.
"""

from __future__ import annotations

import argparse
import ast
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import textwrap
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


DEFAULT_PROMPT_TEMPLATE = textwrap.dedent(
    """
    You are a professional white-box testing assistant.
    Analyze the Python module below and generate test cases targeting
    full statement coverage and branch coverage.

    Requirements:
    1. Analyze control flow for each function.
    2. Generate edge-case aware test cases.
    3. Return output in JSON with this structure:
       {
         "module": "<module_import_path>",
         "functions": [
           {
             "name": "<function_name>",
             "analysis": {
               "total_statements": <int>,
               "total_branches": <int>,
               "control_flow_summary": "<string>"
             },
             "test_cases": [
               {
                 "id": "TC_001",
                 "description": "<string>",
                 "input": {"arg1": <value>},
                 "expected_output": <value>,
                 "expected_exception": <string or null>
               }
             ]
           }
         ],
         "coverage_summary": {
           "statement_coverage_target": "{{COVERAGE_TARGET}}",
           "branch_coverage_target": "{{COVERAGE_TARGET}}"
         }
       }

    Target module path: {{MODULE_PATH}}
    Suggested import path: {{MODULE_IMPORT_PATH}}
    Language: {{LANGUAGE}}

    System requirements / specification:
    {{REQUIREMENTS_TEXT}}

    Module code:
    ```{{LANGUAGE}}
    {{CODE_SNIPPET}}
    ```
    """
).strip()


DEFAULT_PLAN_PROMPT_TEMPLATE = textwrap.dedent(
    """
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
    """
).strip()


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def read_requirements_text(raw_paths: list[str]) -> str:
    if not raw_paths:
        return ""

    chunks: list[str] = []
    for raw_path in raw_paths:
        req_path = Path(raw_path).resolve()
        if not req_path.exists():
            raise FileNotFoundError(f"Requirements file not found: {req_path}")
        chunks.append(f"[Source: {req_path.as_posix()}]\n{read_text(req_path).strip()}")
    return "\n\n".join(chunks)


def parse_dotenv(path: Path) -> dict[str, str]:
    """Parse a simple .env file without external dependencies."""
    env: dict[str, str] = {}
    if not path.exists():
        return env

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if not key:
            continue
        # Remove optional single/double quotes.
        if len(value) >= 2 and ((value[0] == '"' and value[-1] == '"') or (value[0] == "'" and value[-1] == "'")):
            value = value[1:-1]
        env[key] = value
    return env


def merged_env(dotenv_path: Path | None) -> dict[str, str]:
    data = dict(os.environ)
    if dotenv_path is None:
        return data

    file_env = parse_dotenv(dotenv_path)
    # Keep shell env highest priority.
    for k, v in file_env.items():
        if k not in data:
            data[k] = v
    return data


def normalize_chat_completions_url(base_url: str) -> str:
    base = base_url.strip().rstrip("/")
    if not base:
        raise ValueError("LLM base URL is empty.")
    if base.endswith("/chat/completions"):
        return base
    if base.endswith("/v1") or base.endswith("/v4"):
        return base + "/chat/completions"
    return base + "/v1/chat/completions"


def _first_env(env_data: dict[str, str], keys: list[str]) -> str | None:
    for key in keys:
        value = env_data.get(key)
        if value:
            return value
    return None


def resolve_api_config(
    *,
    env_data: dict[str, str],
    api_key: str | None,
    base_url: str | None,
    model: str | None,
    api_key_env_keys: list[str] | None = None,
    base_url_env_keys: list[str] | None = None,
    model_env_keys: list[str] | None = None,
    default_model: str = "glm-4-plus",
) -> tuple[str, str, str]:
    key_candidates = api_key_env_keys or [
        "LLM_TESTGEN_API_KEY",
        "LLM_API_KEY",
        "OPENAI_API_KEY",
        "ZHIPUAI_API_KEY",
    ]
    base_candidates = base_url_env_keys or [
        "LLM_TESTGEN_BASE_URL",
        "LLM_BASE_URL",
        "OPENAI_BASE_URL",
    ]
    model_candidates = model_env_keys or [
        "LLM_TESTGEN_MODEL",
        "LLM_MODEL",
        "OPENAI_MODEL",
    ]

    key = api_key or _first_env(env_data, key_candidates)
    if not key:
        raise ValueError(
            "No API key found. Set LLM_API_KEY / LLM_TESTGEN_API_KEY (or OPENAI_API_KEY / ZHIPUAI_API_KEY) in .env or shell env."
        )

    resolved_base = base_url or _first_env(env_data, base_candidates) or "https://api.openai.com/v1"
    endpoint = normalize_chat_completions_url(resolved_base)

    resolved_model = model or _first_env(env_data, model_candidates) or default_model
    return key, endpoint, resolved_model


def extract_text_from_chat_response(payload: dict[str, Any]) -> str:
    choices = payload.get("choices")
    if not isinstance(choices, list) or not choices:
        raise ValueError("Invalid LLM response: missing choices.")
    first = choices[0]
    if not isinstance(first, dict):
        raise ValueError("Invalid LLM response: malformed first choice.")

    message = first.get("message")
    if not isinstance(message, dict):
        raise ValueError("Invalid LLM response: missing message.")
    content = message.get("content")
    if isinstance(content, str):
        return content

    # Compatible with list-style message content.
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, dict):
                if isinstance(item.get("text"), str):
                    parts.append(item["text"])
                elif isinstance(item.get("content"), str):
                    parts.append(item["content"])
        if parts:
            return "\n".join(parts)

    raise ValueError("Invalid LLM response: unsupported content format.")


def call_chat_completions(
    *,
    endpoint: str,
    api_key: str,
    model: str,
    user_prompt: str,
    system_prompt: str | None,
    temperature: float,
    max_tokens: int | None,
    timeout_seconds: int,
) -> str:
    messages: list[dict[str, str]] = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": user_prompt})

    body: dict[str, Any] = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
    }
    if max_tokens is not None:
        body["max_tokens"] = max_tokens

    request_data = json.dumps(body, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=request_data,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout_seconds) as resp:
            raw = resp.read().decode("utf-8")
    except urllib.error.HTTPError as http_err:
        err_body = http_err.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"LLM API HTTP {http_err.code}: {err_body}") from http_err
    except urllib.error.URLError as net_err:
        raise RuntimeError(f"LLM API network error: {net_err}") from net_err

    payload = json.loads(raw)
    return extract_text_from_chat_response(payload)


def infer_module_import(module_path: Path, project_root: Path) -> str:
    """Infer import path: whitebox_target/validator.py -> whitebox_target.validator"""
    resolved_module = module_path.resolve()
    resolved_root = project_root.resolve()
    try:
        rel = resolved_module.relative_to(resolved_root)
    except ValueError:
        rel = module_path

    parts = list(rel.parts)
    if not parts:
        return module_path.stem

    if parts[-1].endswith(".py"):
        parts[-1] = parts[-1][:-3]
    if parts[-1] == "__init__":
        parts = parts[:-1]

    parts = [p for p in parts if p]
    return ".".join(parts) if parts else module_path.stem


def render_prompt(
    template: str,
    *,
    module_path: Path,
    module_import: str,
    language: str,
    coverage_target: str,
    code_snippet: str,
    requirements_text: str,
) -> str:
    result = template
    result = result.replace("{{MODULE_PATH}}", str(module_path.as_posix()))
    result = result.replace("{{MODULE_IMPORT_PATH}}", module_import)
    result = result.replace("{{LANGUAGE}}", language)
    result = result.replace("{{COVERAGE_TARGET}}", coverage_target)
    result = result.replace("{{CODE_SNIPPET}}", code_snippet)
    result = result.replace("{{REQUIREMENTS_TEXT}}", requirements_text.strip() if requirements_text.strip() else "(Not provided)")
    return result


def validate_plan_payload(plan_data: dict[str, Any]) -> None:
    required_top_keys = ["module", "function_plans", "global_constraints", "input_contract"]
    missing = [k for k in required_top_keys if k not in plan_data]
    if missing:
        raise ValueError(f"Planner output missing required keys: {missing}")

    function_plans = plan_data.get("function_plans")
    if not isinstance(function_plans, list) or not function_plans:
        raise ValueError("Planner output 'function_plans' must be a non-empty list.")

    for idx, fp in enumerate(function_plans, start=1):
        if not isinstance(fp, dict):
            raise ValueError(f"function_plans[{idx}] must be an object.")
        name = fp.get("name")
        min_cases = fp.get("min_cases")
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"function_plans[{idx}].name must be a non-empty string.")
        if min_cases is not None and not isinstance(min_cases, int):
            raise ValueError(f"function_plans[{idx}].min_cases must be integer when provided.")

    input_contract = plan_data.get("input_contract")
    if not isinstance(input_contract, dict):
        raise ValueError("Planner output 'input_contract' must be an object.")


def build_testgen_prompt_from_plan(
    *,
    module_path: Path,
    module_import: str,
    language: str,
    coverage_target: str,
    code_snippet: str,
    requirements_text: str,
    plan_data: dict[str, Any],
) -> str:
    base_prompt = render_prompt(
        DEFAULT_PROMPT_TEMPLATE,
        module_path=module_path,
        module_import=module_import,
        language=language,
        coverage_target=coverage_target,
        code_snippet=code_snippet,
        requirements_text=requirements_text,
    )
    plan_json = json.dumps(plan_data, ensure_ascii=False, indent=2)
    total_min_cases = 0
    function_plans = plan_data.get("function_plans")
    if isinstance(function_plans, list):
        for fp in function_plans:
            if isinstance(fp, dict) and isinstance(fp.get("min_cases"), int):
                total_min_cases += fp["min_cases"]
    if total_min_cases <= 0:
        total_min_cases = 30
    total_cases_cap = min(total_min_cases, 40)

    planner_appendix = textwrap.dedent(
        f"""
        
        ==================== PLANNER OUTPUT (MUST FOLLOW) ====================
        Use the planner output below as hard constraints for generating tests.
        - Keep JSON output parseable.
        - Ensure each test case field "input" is a dict of function kwargs.
        - expected_exception should be null or one of: "ValueError", "TypeError", "Exception".
        - Do not output non-JSON commentary.
        - Keep output concise to avoid truncation.
        - Total generated test cases must be <= {total_cases_cap}.
        - For each function, generate around min_cases in planner output (not much more).
        - Keep analysis fields short (one sentence each).
        - If token budget is tight, reduce case count but keep valid and complete JSON.

        ```json
        {plan_json}
        ```
        """
    ).rstrip()

    return base_prompt + "\n" + planner_appendix + "\n"


def extract_first_json_block(markdown_or_json: str) -> dict[str, Any]:
    """Extract first ```json ... ``` block, or parse raw text as JSON."""
    fence_pattern = re.compile(r"```json\s*(\{.*?\})\s*```", re.DOTALL | re.IGNORECASE)
    match = fence_pattern.search(markdown_or_json)
    if match:
        payload = match.group(1)
        try:
            return json.loads(payload)
        except json.JSONDecodeError:
            return parse_json_like_payload(payload)

    text = markdown_or_json.strip()
    if text.startswith("{") and text.endswith("}"):
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return parse_json_like_payload(text)

    raise ValueError("No JSON object found. Please provide markdown containing a ```json block.")


def _is_word_char(ch: str) -> bool:
    return ch.isalnum() or ch == "_"


def _match_token_at(text: str, index: int, token: str) -> bool:
    end = index + len(token)
    if text[index:end] != token:
        return False
    prev = text[index - 1] if index > 0 else ""
    nxt = text[end] if end < len(text) else ""
    if prev and _is_word_char(prev):
        return False
    if nxt and _is_word_char(nxt):
        return False
    return True


def _json_keywords_to_python(text: str) -> str:
    """
    Convert JSON keywords to Python keywords while preserving quoted strings.
    true  -> True
    false -> False
    null  -> None
    """
    out: list[str] = []
    i = 0
    in_string = False
    quote_char = ""
    escaped = False

    while i < len(text):
        ch = text[i]

        if in_string:
            out.append(ch)
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == quote_char:
                in_string = False
                quote_char = ""
            i += 1
            continue

        if ch == '"' or ch == "'":
            in_string = True
            quote_char = ch
            out.append(ch)
            i += 1
            continue

        if _match_token_at(text, i, "true"):
            out.append("True")
            i += 4
            continue
        if _match_token_at(text, i, "false"):
            out.append("False")
            i += 5
            continue
        if _match_token_at(text, i, "null"):
            out.append("None")
            i += 4
            continue

        out.append(ch)
        i += 1

    return "".join(out)


def parse_json_like_payload(text: str) -> dict[str, Any]:
    """
    Best-effort parser for model outputs that are close to JSON but include
    Python literals (e.g. tuple expected_output) or mixed true/false/null.
    """
    normalized = _json_keywords_to_python(text)
    try:
        data = ast.literal_eval(normalized)
    except (ValueError, SyntaxError) as exc:
        raise ValueError(f"Failed to parse LLM output as JSON/JSON-like payload: {exc}") from exc

    if not isinstance(data, dict):
        raise ValueError("Parsed payload is not a dict/object.")
    return data


def _strip_wrapping_quotes(text: str) -> str:
    out = text.strip()
    for _ in range(3):
        if len(out) >= 2 and ((out[0] == '"' and out[-1] == '"') or (out[0] == "'" and out[-1] == "'")):
            out = out[1:-1].strip()
            continue
        break
    return out


def normalize_exception_name(value: Any) -> str | None:
    if value is None:
        return None
    text = _strip_wrapping_quotes(str(value))
    if not text or text.lower() == "null":
        return None
    if text.lower() in {"none", "noexception", "no_exception"}:
        return None
    # Accept "ValueError: message" style text and keep class name only.
    text = text.split(":", 1)[0].strip()
    # Accept dotted names like "builtins.ValueError".
    if "." in text:
        text = text.rsplit(".", 1)[-1]
    if re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", text):
        return text
    # Fallback keeps generator robust for malformed exception fields.
    return "Exception"


def sanitize_test_name(name: str) -> str:
    s = re.sub(r"[^0-9a-zA-Z_]+", "_", name).strip("_").lower()
    if not s:
        s = "case"
    if s[0].isdigit():
        s = "tc_" + s
    return s


def py_literal(value: Any) -> str:
    return repr(value)


def extract_function_param_map(module_path: Path) -> dict[str, list[str]]:
    source = read_text(module_path)
    parsed = ast.parse(source)
    param_map: dict[str, list[str]] = {}
    for node in parsed.body:
        if isinstance(node, ast.FunctionDef):
            names: list[str] = []
            for arg in node.args.args:
                if arg.arg != "self":
                    names.append(arg.arg)
            param_map[node.name] = names
    return param_map


def generate_pytest_code(data: dict[str, Any], module_import: str, param_map: dict[str, list[str]] | None = None) -> str:
    functions = data.get("functions")
    if not isinstance(functions, list) or not functions:
        raise ValueError("JSON must contain non-empty list field 'functions'.")

    function_names: list[str] = []
    for item in functions:
        name = item.get("name")
        if isinstance(name, str) and name:
            function_names.append(name)

    if not function_names:
        raise ValueError("No function names found in JSON payload.")

    unique_names = sorted(set(function_names))
    import_line = f"from {module_import} import " + ", ".join(unique_names)

    lines: list[str] = []
    lines.append('"""Auto-generated tests by llm_pipeline_tool.py."""')
    lines.append("import sys")
    lines.append("from pathlib import Path")
    lines.append("")
    lines.append("sys.path.insert(0, str(Path(__file__).parent.parent))")
    lines.append("")
    lines.append("import pytest")
    lines.append(import_line)
    lines.append("")

    for function in functions:
        fn_name = function.get("name")
        if not isinstance(fn_name, str) or not fn_name:
            continue

        class_name = "Test" + "".join(part.capitalize() for part in fn_name.split("_")) + "Generated"
        lines.append(f"class {class_name}:")

        test_cases = function.get("test_cases", [])
        if not isinstance(test_cases, list) or not test_cases:
            lines.append("    def test_placeholder(self):")
            lines.append("        assert True")
            lines.append("")
            continue

        for idx, case in enumerate(test_cases, start=1):
            case_id = case.get("id", f"TC_{idx:03d}")
            description = case.get("description", "")
            input_args = case.get("input", {})
            expected_output = case.get("expected_output", None)
            expected_exception = normalize_exception_name(case.get("expected_exception"))

            test_name = sanitize_test_name(str(case_id))
            lines.append(f"    def test_{test_name}(self):")
            if description:
                lines.append(f"        # {description}")
            if not isinstance(input_args, dict):
                fn_params = (param_map or {}).get(fn_name, [])
                if len(fn_params) == 1:
                    input_args = {fn_params[0]: input_args}
                else:
                    input_args = {}
            lines.append(f"        input_args = {py_literal(input_args)}")

            if expected_exception:
                lines.append(f"        with pytest.raises({expected_exception}):")
                lines.append(f"            {fn_name}(**input_args)")
            else:
                lines.append(f"        expected_output = {py_literal(expected_output)}")
                lines.append(f"        assert {fn_name}(**input_args) == expected_output")
            lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def _norm_path(path_like: str) -> str:
    return path_like.replace("\\", "/").lower()


def find_file_coverage_entry(
    *,
    coverage_payload: dict[str, Any],
    module_path: Path,
    project_root: Path,
) -> tuple[str, dict[str, Any]]:
    files = coverage_payload.get("files")
    if not isinstance(files, dict) or not files:
        raise ValueError("Coverage JSON missing 'files' section.")

    target_abs = _norm_path(str(module_path.resolve()))
    try:
        target_rel = _norm_path(str(module_path.resolve().relative_to(project_root.resolve())))
    except ValueError:
        target_rel = _norm_path(module_path.name)

    best_key: str | None = None
    best_score = -1
    for key in files:
        key_norm = _norm_path(key)
        score = 0
        if key_norm == target_abs:
            score = 100
        elif key_norm.endswith("/" + target_rel):
            score = 90
        elif target_rel and target_rel in key_norm:
            score = 70
        elif key_norm.endswith("/" + _norm_path(module_path.name)):
            score = 50
        if score > best_score:
            best_score = score
            best_key = key

    if best_key is None or best_score < 0:
        raise ValueError(f"Cannot locate module coverage entry for: {module_path}")

    entry = files.get(best_key)
    if not isinstance(entry, dict):
        raise ValueError(f"Invalid coverage entry for key: {best_key}")
    return best_key, entry


def _safe_unparse_expr(node: ast.AST, source: str) -> str:
    text = ast.get_source_segment(source, node)
    if isinstance(text, str) and text.strip():
        return text.strip()
    try:
        # py311+
        return ast.unparse(node).strip()
    except Exception:
        return "<expr>"


def count_boolop_extra(expr: ast.AST) -> int:
    extra = 0
    for node in ast.walk(expr):
        if isinstance(node, ast.BoolOp):
            extra += max(0, len(node.values) - 1)
    return extra


def extract_module_static_metrics(module_path: Path) -> dict[str, Any]:
    source = read_text(module_path)
    tree = ast.parse(source)

    function_ranges: dict[str, tuple[int, int]] = {}
    function_args: dict[str, list[str]] = {}
    function_decision_lines: dict[str, list[int]] = {}
    function_condition_points: dict[str, list[dict[str, Any]]] = {}
    function_complexity: dict[str, int] = {}

    for node in tree.body:
        if not isinstance(node, ast.FunctionDef):
            continue

        fn = node.name
        start = node.lineno
        end = getattr(node, "end_lineno", node.lineno)
        function_ranges[fn] = (start, end)
        function_args[fn] = [arg.arg for arg in node.args.args if arg.arg != "self"]

        decision_lines: set[int] = set()
        condition_points: list[dict[str, Any]] = []
        decision_count = 0

        for sub in ast.walk(node):
            if isinstance(sub, ast.If):
                decision_count += 1 + count_boolop_extra(sub.test)
                decision_lines.add(sub.lineno)
                condition_points.append(
                    {
                        "line": sub.lineno,
                        "kind": "if",
                        "expr": _safe_unparse_expr(sub.test, source),
                    }
                )
            elif isinstance(sub, ast.While):
                decision_count += 1 + count_boolop_extra(sub.test)
                decision_lines.add(sub.lineno)
                condition_points.append(
                    {
                        "line": sub.lineno,
                        "kind": "while",
                        "expr": _safe_unparse_expr(sub.test, source),
                    }
                )
            elif isinstance(sub, ast.For):
                decision_count += 1
                decision_lines.add(sub.lineno)
                condition_points.append({"line": sub.lineno, "kind": "for", "expr": "<iter>"})
            elif isinstance(sub, ast.AsyncFor):
                decision_count += 1
                decision_lines.add(sub.lineno)
                condition_points.append({"line": sub.lineno, "kind": "async_for", "expr": "<iter>"})
            elif isinstance(sub, ast.IfExp):
                decision_count += 1 + count_boolop_extra(sub.test)
            elif isinstance(sub, ast.comprehension):
                decision_count += 1 + len(sub.ifs)
            elif isinstance(sub, ast.ExceptHandler):
                decision_count += 1

        function_decision_lines[fn] = sorted(decision_lines)
        function_condition_points[fn] = sorted(condition_points, key=lambda x: (x["line"], x["kind"]))
        function_complexity[fn] = max(1, 1 + decision_count)

    return {
        "function_ranges": function_ranges,
        "function_args": function_args,
        "function_decision_lines": function_decision_lines,
        "function_condition_points": function_condition_points,
        "function_complexity": function_complexity,
    }


class DefUseCollector(ast.NodeVisitor):
    def __init__(self) -> None:
        self.current_function: str | None = None
        self.function_defs: dict[str, dict[int, set[str]]] = {}
        self.function_uses: dict[str, dict[int, set[str]]] = {}

    def _add_def(self, line: int, name: str) -> None:
        if self.current_function is None:
            return
        self.function_defs.setdefault(self.current_function, {}).setdefault(line, set()).add(name)

    def _add_use(self, line: int, name: str) -> None:
        if self.current_function is None:
            return
        self.function_uses.setdefault(self.current_function, {}).setdefault(line, set()).add(name)

    def visit_FunctionDef(self, node: ast.FunctionDef) -> Any:
        prev = self.current_function
        self.current_function = node.name
        self.function_defs.setdefault(node.name, {})
        self.function_uses.setdefault(node.name, {})

        for arg in node.args.args:
            if arg.arg != "self":
                self._add_def(node.lineno, arg.arg)
        if node.args.vararg is not None:
            self._add_def(node.lineno, node.args.vararg.arg)
        if node.args.kwarg is not None:
            self._add_def(node.lineno, node.args.kwarg.arg)

        for stmt in node.body:
            self.visit(stmt)
        self.current_function = prev
        return None

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> Any:
        # Reuse same treatment for async defs.
        cast_node = ast.FunctionDef(  # type: ignore[call-arg]
            name=node.name,
            args=node.args,
            body=node.body,
            decorator_list=node.decorator_list,
            returns=node.returns,
            type_comment=node.type_comment,
        )
        cast_node.lineno = node.lineno
        cast_node.col_offset = node.col_offset
        cast_node.end_lineno = getattr(node, "end_lineno", node.lineno)
        cast_node.end_col_offset = getattr(node, "end_col_offset", node.col_offset)
        return self.visit_FunctionDef(cast_node)

    def visit_Name(self, node: ast.Name) -> Any:
        if isinstance(node.ctx, ast.Store):
            self._add_def(node.lineno, node.id)
        elif isinstance(node.ctx, ast.Load):
            self._add_use(node.lineno, node.id)
        return self.generic_visit(node)

    def visit_AugAssign(self, node: ast.AugAssign) -> Any:
        # x += y means x is both use and def.
        if isinstance(node.target, ast.Name):
            self._add_use(node.lineno, node.target.id)
        self.visit(node.target)
        self.visit(node.value)
        return None


def extract_def_use_maps(module_path: Path) -> tuple[dict[str, dict[int, set[str]]], dict[str, dict[int, set[str]]]]:
    tree = ast.parse(read_text(module_path))
    collector = DefUseCollector()
    collector.visit(tree)
    return collector.function_defs, collector.function_uses


def infer_static_du_pairs(
    *,
    function_defs: dict[str, dict[int, set[str]]],
    function_uses: dict[str, dict[int, set[str]]],
) -> set[tuple[str, str, int, int]]:
    pairs: set[tuple[str, str, int, int]] = set()

    functions = sorted(set(function_defs.keys()) | set(function_uses.keys()))
    for fn in functions:
        defs_by_var: dict[str, list[int]] = {}
        uses_by_line = function_uses.get(fn, {})
        defs_by_line = function_defs.get(fn, {})

        for line, names in defs_by_line.items():
            for name in names:
                defs_by_var.setdefault(name, []).append(line)

        for name in defs_by_var:
            defs_by_var[name].sort()

        for use_line, names in uses_by_line.items():
            for name in names:
                defs = defs_by_var.get(name, [])
                prev_defs = [d for d in defs if d <= use_line]
                if not prev_defs:
                    continue
                def_line = prev_defs[-1]
                pairs.add((fn, name, def_line, use_line))
    return pairs


def run_pytest_with_coverage_json(
    *,
    project_root: Path,
    module_import: str,
    test_targets: list[str],
    extra_pytest_args: list[str],
    coverage_json_out: Path,
    timeout_seconds: int,
) -> tuple[int, str, str]:
    env = dict(os.environ)
    env.setdefault("PYTEST_DISABLE_PLUGIN_AUTOLOAD", "1")

    cmd = [
        sys.executable,
        "-m",
        "pytest",
        "-p",
        "pytest_cov",
        *test_targets,
        *extra_pytest_args,
        f"--cov={module_import}",
        "--cov-branch",
        f"--cov-report=json:{coverage_json_out.as_posix()}",
        "--cov-report=term-missing",
    ]
    completed = subprocess.run(
        cmd,
        cwd=str(project_root),
        env=env,
        check=False,
        capture_output=True,
        text=True,
        timeout=timeout_seconds,
    )
    return completed.returncode, completed.stdout, completed.stderr


def collect_pytest_nodeids(
    *,
    project_root: Path,
    test_targets: list[str],
    timeout_seconds: int,
) -> list[str]:
    env = dict(os.environ)
    env.setdefault("PYTEST_DISABLE_PLUGIN_AUTOLOAD", "1")

    cmd = [sys.executable, "-m", "pytest", "--collect-only", "-q", *test_targets]
    completed = subprocess.run(
        cmd,
        cwd=str(project_root),
        env=env,
        check=False,
        capture_output=True,
        text=True,
        timeout=timeout_seconds,
    )
    if completed.returncode != 0:
        return []

    nodeids: list[str] = []
    for raw_line in completed.stdout.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if "::" not in line:
            continue
        if line.startswith("="):
            continue
        if "collected " in line:
            continue
        nodeids.append(line)
    return nodeids


def gather_function_path_signatures(
    *,
    project_root: Path,
    module_import: str,
    module_path: Path,
    function_ranges: dict[str, tuple[int, int]],
    test_targets: list[str],
    timeout_seconds: int,
    max_tests: int,
    temp_root: Path,
) -> dict[str, set[tuple[str, ...]]]:
    signatures: dict[str, set[tuple[str, ...]]] = {fn: set() for fn in function_ranges}

    nodeids = collect_pytest_nodeids(
        project_root=project_root,
        test_targets=test_targets,
        timeout_seconds=timeout_seconds,
    )
    if not nodeids:
        return signatures

    sampled = nodeids[:max_tests]
    for idx, nodeid in enumerate(sampled, start=1):
        node_hash = hashlib.md5(nodeid.encode("utf-8")).hexdigest()[:12]
        cov_json = temp_root / f"cov_one_{idx:04d}_{node_hash}.json"
        if cov_json.exists():
            cov_json.unlink(missing_ok=True)

        rc, _, _ = run_pytest_with_coverage_json(
            project_root=project_root,
            module_import=module_import,
            test_targets=[nodeid],
            extra_pytest_args=["-q"],
            coverage_json_out=cov_json,
            timeout_seconds=timeout_seconds,
        )
        if rc != 0 or not cov_json.exists():
            continue
        payload = json.loads(cov_json.read_text(encoding="utf-8"))
        _, entry = find_file_coverage_entry(
            coverage_payload=payload,
            module_path=module_path,
            project_root=project_root,
        )
        executed_lines = set(entry.get("executed_lines", []))
        executed_branches = [tuple(x) for x in entry.get("executed_branches", []) if isinstance(x, list) and len(x) == 2]

        for fn, (start, end) in function_ranges.items():
            fn_lines = sorted(line for line in executed_lines if start <= line <= end)
            fn_branches = sorted((a, b) for (a, b) in executed_branches if start <= a <= end)
            if not fn_lines and not fn_branches:
                continue
            sig_parts: list[str] = [f"L{ln}" for ln in fn_lines]
            sig_parts.extend(f"B{a}->{b}" for (a, b) in fn_branches)
            signatures[fn].add(tuple(sig_parts))

        cov_json.unlink(missing_ok=True)

    return signatures


def run_du_trace_pytest(
    *,
    project_root: Path,
    module_path: Path,
    test_targets: list[str],
    function_defs: dict[str, dict[int, set[str]]],
    function_uses: dict[str, dict[int, set[str]]],
    function_args: dict[str, list[str]],
) -> tuple[int, set[tuple[str, str, int, int]]]:
    env = dict(os.environ)
    env.setdefault("PYTEST_DISABLE_PLUGIN_AUTOLOAD", "1")
    os.environ.setdefault("PYTEST_DISABLE_PLUGIN_AUTOLOAD", env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"])

    module_norm = _norm_path(str(module_path.resolve()))
    tracked_functions = set(function_defs.keys()) | set(function_uses.keys()) | set(function_args.keys())

    active_state: dict[int, dict[str, Any]] = {}
    dynamic_pairs: set[tuple[str, str, int, int]] = set()

    def tracer(frame: Any, event: str, arg: Any) -> Any:
        file_norm = _norm_path(frame.f_code.co_filename)
        if file_norm != module_norm:
            return tracer

        fn_name = frame.f_code.co_name
        if fn_name not in tracked_functions:
            return tracer

        frame_id = id(frame)
        if event == "call":
            start_line = frame.f_code.co_firstlineno
            last_def: dict[str, int] = {}
            for arg_name in function_args.get(fn_name, []):
                last_def[arg_name] = start_line
            active_state[frame_id] = {"function": fn_name, "last_def": last_def}
            return tracer

        state = active_state.get(frame_id)
        if state is None:
            return tracer

        if event == "line":
            line = frame.f_lineno
            current_fn = state["function"]
            last_def = state["last_def"]

            uses_on_line = function_uses.get(current_fn, {}).get(line, set())
            for var in uses_on_line:
                if var in last_def:
                    dynamic_pairs.add((current_fn, var, last_def[var], line))

            defs_on_line = function_defs.get(current_fn, {}).get(line, set())
            for var in defs_on_line:
                last_def[var] = line
            return tracer

        if event in ("return", "exception"):
            active_state.pop(frame_id, None)
            return tracer

        return tracer

    prev_cwd = Path.cwd()
    prev_sys_path = list(sys.path)
    sys.path.insert(0, str(project_root))
    try:
        os.chdir(project_root)
        import pytest  # local import to keep startup lightweight when command is unused

        sys.settrace(tracer)
        try:
            ret_code = pytest.main([*test_targets, "-q"])
        finally:
            sys.settrace(None)
    finally:
        os.chdir(prev_cwd)
        sys.path[:] = prev_sys_path

    return ret_code, dynamic_pairs


def to_percent(covered: int, total: int) -> float:
    if total <= 0:
        return 0.0
    return round((covered / total) * 100.0, 2)


def build_metrics_markdown(report: dict[str, Any]) -> str:
    generated_at = report["meta"]["generated_at"]
    module_import = report["meta"]["module_import"]
    module_path = report["meta"]["module_path"]

    stmt = report["statement"]
    br = report["branch"]
    cond = report["condition_lite"]
    path = report["path_lite"]
    du = report["du_lite"]

    lines: list[str] = []
    lines.append("# V4-Lite 白盒指标统计")
    lines.append("")
    lines.append("## 1. 元信息")
    lines.append("")
    lines.append("| 项目 | 内容 |")
    lines.append("|---|---|")
    lines.append(f"| 生成时间 | `{generated_at}` |")
    lines.append(f"| 目标模块 | `{module_path}` |")
    lines.append(f"| 模块导入路径 | `{module_import}` |")
    lines.append(f"| 测试目标 | `{', '.join(report['meta']['test_targets'])}` |")
    lines.append(f"| 统计口径 | `V4-Lite（条件/路径/d-u 为工程化近似口径）` |")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 2. 总体指标")
    lines.append("")
    lines.append("| 指标 | 覆盖率 | 覆盖数 | 总数 |")
    lines.append("|---|---:|---:|---:|")
    lines.append(f"| 语句覆盖率 | {stmt['coverage_percent']}% | {stmt['covered']} | {stmt['total']} |")
    lines.append(f"| 分支覆盖率 | {br['coverage_percent']}% | {br['covered']} | {br['total']} |")
    lines.append(f"| 条件覆盖率（Lite） | {cond['coverage_percent']}% | {cond['covered_outcomes']} | {cond['total_outcomes']} |")
    lines.append(f"| 路径覆盖率（Basis Path Lite） | {path['coverage_percent']}% | {path['observed_paths']} | {path['target_paths']} |")
    lines.append(f"| d-u覆盖率（Lite） | {du['coverage_percent']}% | {du['covered_pairs']} | {du['total_pairs']} |")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 3. 函数级明细")
    lines.append("")
    lines.append("| 函数 | 圈复杂度 | 目标路径 | 已观测路径 | 条件结果覆盖 | d-u命中 |")
    lines.append("|---|---:|---:|---:|---|---|")
    for item in report["functions"]:
        cond_text = f"{item['condition']['covered_outcomes']}/{item['condition']['total_outcomes']}"
        du_text = f"{item['du']['covered_pairs']}/{item['du']['total_pairs']}"
        lines.append(
            f"| `{item['name']}` | {item['cyclomatic_complexity']} | {item['path']['target_paths']} | {item['path']['observed_paths']} | {cond_text} | {du_text} |"
        )
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 4. 口径说明（V4-Lite）")
    lines.append("")
    lines.append("| 指标 | 口径说明 |")
    lines.append("|---|---|")
    lines.append("| 条件覆盖率（Lite） | 使用判定点（if/while/for）的分支结果命中率近似条件覆盖。 |")
    lines.append("| 路径覆盖率（Lite） | 使用圈复杂度作为基础路径目标；以“单测粒度的执行签名”估计已观测路径。 |")
    lines.append("| d-u覆盖率（Lite） | 基于函数内变量定义/使用的静态候选对与动态命中对做比例统计。 |")
    lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def build_metrics_comparison(
    *,
    left_name: str,
    right_name: str,
    left_report: dict[str, Any],
    right_report: dict[str, Any],
) -> tuple[dict[str, Any], str]:
    metric_paths = [
        ("statement", "coverage_percent"),
        ("branch", "coverage_percent"),
        ("condition_lite", "coverage_percent"),
        ("path_lite", "coverage_percent"),
        ("du_lite", "coverage_percent"),
    ]

    deltas: dict[str, float] = {}
    for top, key in metric_paths:
        lval = float(left_report.get(top, {}).get(key, 0.0))
        rval = float(right_report.get(top, {}).get(key, 0.0))
        deltas[top] = round(rval - lval, 2)

    summary = {
        "left_name": left_name,
        "right_name": right_name,
        "left_module": left_report.get("meta", {}).get("module_path"),
        "right_module": right_report.get("meta", {}).get("module_path"),
        "metrics": {
            "statement": {
                left_name: left_report.get("statement", {}),
                right_name: right_report.get("statement", {}),
                "delta_pp": deltas["statement"],
            },
            "branch": {
                left_name: left_report.get("branch", {}),
                right_name: right_report.get("branch", {}),
                "delta_pp": deltas["branch"],
            },
            "condition_lite": {
                left_name: left_report.get("condition_lite", {}),
                right_name: right_report.get("condition_lite", {}),
                "delta_pp": deltas["condition_lite"],
            },
            "path_lite": {
                left_name: left_report.get("path_lite", {}),
                right_name: right_report.get("path_lite", {}),
                "delta_pp": deltas["path_lite"],
            },
            "du_lite": {
                left_name: left_report.get("du_lite", {}),
                right_name: right_report.get("du_lite", {}),
                "delta_pp": deltas["du_lite"],
            },
        },
        "generated_at": dt.datetime.now().isoformat(timespec="seconds"),
    }

    md_lines: list[str] = []
    md_lines.append("# V4-Lite 指标对比（AI vs 手工）")
    md_lines.append("")
    md_lines.append("## 1. 对比对象")
    md_lines.append("")
    md_lines.append("| 项目 | 内容 |")
    md_lines.append("|---|---|")
    md_lines.append(f"| 左侧方案 | `{left_name}` |")
    md_lines.append(f"| 右侧方案 | `{right_name}` |")
    md_lines.append(f"| 左侧模块 | `{summary['left_module']}` |")
    md_lines.append(f"| 右侧模块 | `{summary['right_module']}` |")
    md_lines.append("")
    md_lines.append("---")
    md_lines.append("")
    md_lines.append("## 2. 总体指标对比")
    md_lines.append("")
    md_lines.append("| 指标 | " + left_name + " | " + right_name + " | 差值（右-左, pp） |")
    md_lines.append("|---|---:|---:|---:|")
    md_lines.append(
        f"| 语句覆盖率 | {left_report.get('statement', {}).get('coverage_percent', 0.0)}% | "
        f"{right_report.get('statement', {}).get('coverage_percent', 0.0)}% | {deltas['statement']} |"
    )
    md_lines.append(
        f"| 分支覆盖率 | {left_report.get('branch', {}).get('coverage_percent', 0.0)}% | "
        f"{right_report.get('branch', {}).get('coverage_percent', 0.0)}% | {deltas['branch']} |"
    )
    md_lines.append(
        f"| 条件覆盖率（Lite） | {left_report.get('condition_lite', {}).get('coverage_percent', 0.0)}% | "
        f"{right_report.get('condition_lite', {}).get('coverage_percent', 0.0)}% | {deltas['condition_lite']} |"
    )
    md_lines.append(
        f"| 路径覆盖率（Lite） | {left_report.get('path_lite', {}).get('coverage_percent', 0.0)}% | "
        f"{right_report.get('path_lite', {}).get('coverage_percent', 0.0)}% | {deltas['path_lite']} |"
    )
    md_lines.append(
        f"| d-u覆盖率（Lite） | {left_report.get('du_lite', {}).get('coverage_percent', 0.0)}% | "
        f"{right_report.get('du_lite', {}).get('coverage_percent', 0.0)}% | {deltas['du_lite']} |"
    )
    md_lines.append("")
    md_lines.append("---")
    md_lines.append("")
    md_lines.append("## 3. 统计口径")
    md_lines.append("")
    md_lines.append("| 指标 | 口径说明 |")
    md_lines.append("|---|---|")
    md_lines.append("| 条件覆盖率（Lite） | 判定点分支结果命中率近似条件覆盖。 |")
    md_lines.append("| 路径覆盖率（Lite） | 以圈复杂度作目标路径，按单测执行签名估计观测路径。 |")
    md_lines.append("| d-u覆盖率（Lite） | 静态候选 def-use 对 与 动态命中对 的比例。 |")
    md_lines.append("")

    return summary, "\n".join(md_lines).rstrip() + "\n"


def cmd_prepare(args: argparse.Namespace) -> int:
    project_root = Path(args.project_root).resolve()
    module_path = Path(args.module).resolve()
    prompt_out = Path(args.prompt_out).resolve()

    if not module_path.exists():
        raise FileNotFoundError(f"Module file not found: {module_path}")

    module_import = args.module_import or infer_module_import(module_path, project_root)
    code_snippet = read_text(module_path)
    requirements_text = read_requirements_text(args.requirements_file)

    template = DEFAULT_PROMPT_TEMPLATE
    if args.template:
        template = read_text(Path(args.template).resolve())

    prompt = render_prompt(
        template,
        module_path=module_path,
        module_import=module_import,
        language=args.language,
        coverage_target=args.coverage_target,
        code_snippet=code_snippet,
        requirements_text=requirements_text,
    )
    write_text(prompt_out, prompt)
    print(f"[OK] Prompt generated: {prompt_out}")
    print(f"[INFO] Suggested module import path: {module_import}")
    if args.requirements_file:
        print(f"[INFO] Included requirements files: {len(args.requirements_file)}")
    return 0


def cmd_plan_prompt(args: argparse.Namespace) -> int:
    project_root = Path(args.project_root).resolve()
    module_path = Path(args.module).resolve()
    plan_out = Path(args.plan_out).resolve()
    prompt_out = Path(args.prompt_out).resolve()

    if not module_path.exists():
        raise FileNotFoundError(f"Module file not found: {module_path}")

    module_import = args.module_import or infer_module_import(module_path, project_root)
    code_snippet = read_text(module_path)
    requirements_text = read_requirements_text(args.requirements_file)

    planner_template = DEFAULT_PLAN_PROMPT_TEMPLATE
    if args.planner_template:
        planner_template = read_text(Path(args.planner_template).resolve())

    planner_prompt = render_prompt(
        planner_template,
        module_path=module_path,
        module_import=module_import,
        language=args.language,
        coverage_target=args.coverage_target,
        code_snippet=code_snippet,
        requirements_text=requirements_text,
    )

    dotenv_path = Path(args.env_file).resolve() if args.env_file else None
    env_data = merged_env(dotenv_path)
    api_key, endpoint, model = resolve_api_config(
        env_data=env_data,
        api_key=args.planner_api_key,
        base_url=args.planner_base_url,
        model=args.planner_model,
        api_key_env_keys=[
            "LLM_PLANNER_API_KEY",
            "LLM_API_KEY",
            "OPENAI_API_KEY",
            "ZHIPUAI_API_KEY",
        ],
        base_url_env_keys=[
            "LLM_PLANNER_BASE_URL",
            "LLM_BASE_URL",
            "OPENAI_BASE_URL",
        ],
        model_env_keys=[
            "LLM_PLANNER_MODEL",
            "LLM_MODEL",
            "OPENAI_MODEL",
        ],
    )
    system_prompt = (
        args.planner_system_prompt
        or env_data.get("LLM_PLANNER_SYSTEM_PROMPT")
        or env_data.get("LLM_SYSTEM_PROMPT")
    )

    print(f"[RUN] Calling planner endpoint: {endpoint}")
    print(f"[INFO] Planner model: {model}")
    planner_output = call_chat_completions(
        endpoint=endpoint,
        api_key=api_key,
        model=model,
        user_prompt=planner_prompt,
        system_prompt=system_prompt,
        temperature=args.temperature,
        max_tokens=args.max_tokens,
        timeout_seconds=args.timeout_seconds,
    )
    write_text(plan_out, planner_output)
    print(f"[OK] Planner raw output saved: {plan_out}")

    plan_data = extract_first_json_block(planner_output)
    validate_plan_payload(plan_data)

    final_prompt = build_testgen_prompt_from_plan(
        module_path=module_path,
        module_import=module_import,
        language=args.language,
        coverage_target=args.coverage_target,
        code_snippet=code_snippet,
        requirements_text=requirements_text,
        plan_data=plan_data,
    )
    write_text(prompt_out, final_prompt)
    print(f"[OK] Test-generation prompt generated from plan: {prompt_out}")
    print(f"[INFO] Suggested module import path: {module_import}")
    if args.requirements_file:
        print(f"[INFO] Included requirements files: {len(args.requirements_file)}")
    return 0


def cmd_build_tests(args: argparse.Namespace) -> int:
    project_root = Path(args.project_root).resolve()
    module_path = Path(args.module).resolve()
    module_import = args.module_import or infer_module_import(module_path, project_root)

    llm_output = read_text(Path(args.llm_output).resolve())
    data = extract_first_json_block(llm_output)
    param_map = extract_function_param_map(module_path)
    test_code = generate_pytest_code(data, module_import, param_map=param_map)

    test_out = Path(args.test_out).resolve()
    write_text(test_out, test_code)
    print(f"[OK] Pytest file generated: {test_out}")
    return 0


def cmd_generate(args: argparse.Namespace) -> int:
    prompt_in = Path(args.prompt_in).resolve()
    if not prompt_in.exists():
        raise FileNotFoundError(f"Prompt file not found: {prompt_in}")

    dotenv_path = Path(args.env_file).resolve() if args.env_file else None
    env_data = merged_env(dotenv_path)

    api_key, endpoint, model = resolve_api_config(
        env_data=env_data,
        api_key=args.api_key,
        base_url=args.base_url,
        model=args.model,
    )
    system_prompt = args.system_prompt or env_data.get("LLM_SYSTEM_PROMPT")
    prompt_text = read_text(prompt_in)

    print(f"[RUN] Calling LLM endpoint: {endpoint}")
    print(f"[INFO] Model: {model}")
    llm_text = call_chat_completions(
        endpoint=endpoint,
        api_key=api_key,
        model=model,
        user_prompt=prompt_text,
        system_prompt=system_prompt,
        temperature=args.temperature,
        max_tokens=args.max_tokens,
        timeout_seconds=args.timeout_seconds,
    )

    llm_output_path = Path(args.llm_output).resolve()
    write_text(llm_output_path, llm_text)
    print(f"[OK] LLM output saved: {llm_output_path}")
    return 0


def cmd_measure_metrics(args: argparse.Namespace) -> int:
    project_root = Path(args.project_root).resolve()
    module_path = Path(args.module).resolve()
    if not module_path.exists():
        raise FileNotFoundError(f"Module file not found: {module_path}")

    module_import = args.module_import or infer_module_import(module_path, project_root)
    test_targets = args.test_target
    if not test_targets:
        raise ValueError("Please provide at least one --test-target.")

    temp_root = (project_root / "llm_tool_materials" / ".llm_metrics_tmp").resolve()
    temp_root.mkdir(parents=True, exist_ok=True)

    static_data = extract_module_static_metrics(module_path)
    function_ranges: dict[str, tuple[int, int]] = static_data["function_ranges"]
    function_args: dict[str, list[str]] = static_data["function_args"]
    function_decision_lines: dict[str, list[int]] = static_data["function_decision_lines"]
    function_condition_points: dict[str, list[dict[str, Any]]] = static_data["function_condition_points"]
    function_complexity: dict[str, int] = static_data["function_complexity"]

    # 1) statement + branch from coverage.py JSON report
    cov_json_path = temp_root / "coverage_metrics_main.json"
    if cov_json_path.exists():
        cov_json_path.unlink(missing_ok=True)
    rc_cov, stdout_cov, stderr_cov = run_pytest_with_coverage_json(
        project_root=project_root,
        module_import=module_import,
        test_targets=test_targets,
        extra_pytest_args=args.pytest_args,
        coverage_json_out=cov_json_path,
        timeout_seconds=args.timeout_seconds,
    )
    if not cov_json_path.exists():
        raise RuntimeError(
            "Coverage JSON report not generated. "
            "Please ensure pytest-cov is installed and test targets are valid.\n"
            f"[pytest stdout]\n{stdout_cov}\n"
            f"[pytest stderr]\n{stderr_cov}\n"
        )
    coverage_payload = json.loads(cov_json_path.read_text(encoding="utf-8"))
    coverage_key, coverage_entry = find_file_coverage_entry(
        coverage_payload=coverage_payload,
        module_path=module_path,
        project_root=project_root,
    )

    summary = coverage_entry.get("summary", {}) if isinstance(coverage_entry.get("summary"), dict) else {}
    executed_lines = set(coverage_entry.get("executed_lines", []))
    missing_lines = set(coverage_entry.get("missing_lines", []))

    executed_branches_raw = coverage_entry.get("executed_branches", [])
    missing_branches_raw = coverage_entry.get("missing_branches", [])
    executed_branches = {
        (int(pair[0]), int(pair[1]))
        for pair in executed_branches_raw
        if isinstance(pair, list) and len(pair) == 2
    }
    missing_branches = {
        (int(pair[0]), int(pair[1]))
        for pair in missing_branches_raw
        if isinstance(pair, list) and len(pair) == 2
    }
    all_branches = executed_branches | missing_branches

    total_statements = int(summary.get("num_statements", len(executed_lines) + len(missing_lines)))
    covered_statements = int(summary.get("covered_lines", len(executed_lines)))
    total_branches = int(summary.get("num_branches", len(all_branches)))
    covered_branches = int(summary.get("covered_branches", len(executed_branches)))

    # 2) condition coverage (Lite): decision-line branch outcome coverage
    all_outcomes_by_line: dict[int, set[tuple[int, int]]] = {}
    covered_outcomes_by_line: dict[int, set[tuple[int, int]]] = {}
    for arc in all_branches:
        all_outcomes_by_line.setdefault(arc[0], set()).add(arc)
    for arc in executed_branches:
        covered_outcomes_by_line.setdefault(arc[0], set()).add(arc)

    # 3) path coverage (Lite): basis paths target from cyclomatic complexity, observed signatures by test case
    path_signatures = gather_function_path_signatures(
        project_root=project_root,
        module_import=module_import,
        module_path=module_path,
        function_ranges=function_ranges,
        test_targets=test_targets,
        timeout_seconds=args.timeout_seconds,
        max_tests=args.path_max_tests,
        temp_root=temp_root,
    )

    # 4) d-u coverage (Lite): static candidate pairs + dynamic traced hits
    function_defs, function_uses = extract_def_use_maps(module_path)
    static_du_pairs = infer_static_du_pairs(function_defs=function_defs, function_uses=function_uses)
    rc_du, dynamic_du_hits = run_du_trace_pytest(
        project_root=project_root,
        module_path=module_path,
        test_targets=test_targets,
        function_defs=function_defs,
        function_uses=function_uses,
        function_args=function_args,
    )
    du_hits = static_du_pairs & dynamic_du_hits

    function_reports: list[dict[str, Any]] = []
    total_condition_outcomes = 0
    covered_condition_outcomes = 0
    total_target_paths = 0
    observed_paths = 0

    for fn in sorted(function_ranges.keys()):
        start, end = function_ranges[fn]
        decision_lines = function_decision_lines.get(fn, [])
        condition_points = function_condition_points.get(fn, [])

        fn_total_outcomes = 0
        fn_covered_outcomes = 0
        for line in decision_lines:
            outcomes = all_outcomes_by_line.get(line, set())
            covered = covered_outcomes_by_line.get(line, set())
            fn_total_outcomes += len(outcomes)
            fn_covered_outcomes += len(covered)
        total_condition_outcomes += fn_total_outcomes
        covered_condition_outcomes += fn_covered_outcomes

        target_paths = int(function_complexity.get(fn, 1))
        observed_fn_paths = len(path_signatures.get(fn, set()))
        total_target_paths += target_paths
        observed_paths += min(observed_fn_paths, target_paths)

        fn_static_du = {pair for pair in static_du_pairs if pair[0] == fn}
        fn_hit_du = {pair for pair in du_hits if pair[0] == fn}

        function_reports.append(
            {
                "name": fn,
                "line_range": {"start": start, "end": end},
                "cyclomatic_complexity": target_paths,
                "condition_points": condition_points,
                "condition": {
                    "covered_outcomes": fn_covered_outcomes,
                    "total_outcomes": fn_total_outcomes,
                    "coverage_percent": to_percent(fn_covered_outcomes, fn_total_outcomes),
                },
                "path": {
                    "target_paths": target_paths,
                    "observed_paths": observed_fn_paths,
                    "coverage_percent": to_percent(min(observed_fn_paths, target_paths), target_paths),
                },
                "du": {
                    "covered_pairs": len(fn_hit_du),
                    "total_pairs": len(fn_static_du),
                    "coverage_percent": to_percent(len(fn_hit_du), len(fn_static_du)),
                },
            }
        )

    report = {
        "meta": {
            "generated_at": dt.datetime.now().isoformat(timespec="seconds"),
            "project_root": str(project_root),
            "module_path": str(module_path),
            "module_import": module_import,
            "test_targets": test_targets,
            "coverage_entry_key": coverage_key,
            "pytest_return_code": rc_cov,
            "pytest_du_trace_return_code": rc_du,
        },
        "statement": {
            "covered": covered_statements,
            "total": total_statements,
            "coverage_percent": to_percent(covered_statements, total_statements),
            "missing_lines": sorted(missing_lines),
        },
        "branch": {
            "covered": covered_branches,
            "total": total_branches,
            "coverage_percent": to_percent(covered_branches, total_branches),
            "missing_branches": sorted(list(missing_branches)),
            "partial_branches": int(summary.get("num_partial_branches", 0)),
        },
        "condition_lite": {
            "covered_outcomes": covered_condition_outcomes,
            "total_outcomes": total_condition_outcomes,
            "coverage_percent": to_percent(covered_condition_outcomes, total_condition_outcomes),
        },
        "path_lite": {
            "observed_paths": observed_paths,
            "target_paths": total_target_paths,
            "coverage_percent": to_percent(observed_paths, total_target_paths),
            "path_max_tests": args.path_max_tests,
        },
        "du_lite": {
            "covered_pairs": len(du_hits),
            "total_pairs": len(static_du_pairs),
            "coverage_percent": to_percent(len(du_hits), len(static_du_pairs)),
        },
        "functions": function_reports,
        "raw_pytest_output": {
            "coverage_stdout": stdout_cov,
            "coverage_stderr": stderr_cov,
        },
    }

    metrics_json_out = Path(args.metrics_json_out).resolve()
    metrics_md_out = Path(args.metrics_md_out).resolve()
    write_text(metrics_json_out, json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    write_text(metrics_md_out, build_metrics_markdown(report))

    print(f"[OK] V4-Lite metrics JSON: {metrics_json_out}")
    print(f"[OK] V4-Lite metrics markdown: {metrics_md_out}")
    print(
        "[INFO] Coverage summary: "
        f"stmt={report['statement']['coverage_percent']}%, "
        f"branch={report['branch']['coverage_percent']}%, "
        f"cond-lite={report['condition_lite']['coverage_percent']}%, "
        f"path-lite={report['path_lite']['coverage_percent']}%, "
        f"du-lite={report['du_lite']['coverage_percent']}%"
    )

    if rc_cov != 0:
        print(f"[WARN] pytest (coverage run) exited with code {rc_cov}. Metrics still generated from available data.")
    if rc_du != 0:
        print(f"[WARN] pytest (d-u trace run) exited with code {rc_du}. d-u coverage may be incomplete.")
    return 0


def cmd_compare_metrics(args: argparse.Namespace) -> int:
    left_json = Path(args.left_json).resolve()
    right_json = Path(args.right_json).resolve()
    if not left_json.exists():
        raise FileNotFoundError(f"Left metrics JSON not found: {left_json}")
    if not right_json.exists():
        raise FileNotFoundError(f"Right metrics JSON not found: {right_json}")

    left_report = json.loads(read_text(left_json))
    right_report = json.loads(read_text(right_json))
    compare_data, compare_md = build_metrics_comparison(
        left_name=args.left_name,
        right_name=args.right_name,
        left_report=left_report,
        right_report=right_report,
    )

    md_out = Path(args.out_md).resolve()
    write_text(md_out, compare_md)
    print(f"[OK] Metrics comparison markdown: {md_out}")

    if args.out_json:
        json_out = Path(args.out_json).resolve()
        write_text(json_out, json.dumps(compare_data, ensure_ascii=False, indent=2) + "\n")
        print(f"[OK] Metrics comparison JSON: {json_out}")

    return 0


def cmd_run(args: argparse.Namespace) -> int:
    # Step 1: prepare prompt
    prepare_args = argparse.Namespace(
        project_root=args.project_root,
        module=args.module,
        module_import=args.module_import,
        template=args.template,
        language=args.language,
        coverage_target=args.coverage_target,
        prompt_out=args.prompt_out,
        requirements_file=args.requirements_file,
    )
    cmd_prepare(prepare_args)

    # Step 2: optional call LLM
    if args.auto_llm:
        gen_args = argparse.Namespace(
            prompt_in=args.prompt_out,
            llm_output=args.llm_output,
            env_file=args.env_file,
            api_key=args.api_key,
            base_url=args.base_url,
            model=args.model,
            system_prompt=args.system_prompt,
            temperature=args.temperature,
            max_tokens=args.max_tokens,
            timeout_seconds=args.timeout_seconds,
        )
        cmd_generate(gen_args)

    # Step 3: optional build tests
    if args.llm_output:
        build_args = argparse.Namespace(
            project_root=args.project_root,
            module=args.module,
            module_import=args.module_import,
            llm_output=args.llm_output,
            test_out=args.test_out,
        )
        cmd_build_tests(build_args)
    else:
        print("[NEXT] No --llm-output provided. Send generated prompt to LLM, then rerun with --llm-output.")
        return 0

    # Step 4: optional run pytest
    if args.run_pytest:
        test_out = str(Path(args.test_out).resolve())
        cmd = ["pytest", test_out] + args.pytest_args
        print("[RUN] " + " ".join(cmd))
        completed = subprocess.run(cmd, check=False)
        if completed.returncode != 0:
            print(f"[WARN] pytest exited with code: {completed.returncode}")
            return completed.returncode
        print("[OK] pytest finished successfully.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="LLM white-box testing pipeline prototype")
    parser.add_argument("--project-root", default=".", help="Project root directory (default: current directory)")

    subparsers = parser.add_subparsers(dest="command", required=True)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--module", required=True, help="Target module file path, e.g. whitebox_target/validator.py")
    common.add_argument("--module-import", default=None, help="Optional explicit import path, e.g. whitebox_target.validator")

    p_prepare = subparsers.add_parser("prepare", parents=[common], help="Generate prompt file from target module")
    p_prepare.add_argument("--template", default=None, help="Optional template file path")
    p_prepare.add_argument("--language", default="python", help="Code language label in fenced block")
    p_prepare.add_argument("--coverage-target", default="100%", help="Coverage target text for prompt")
    p_prepare.add_argument(
        "--requirements-file",
        action="append",
        default=[],
        help="Optional requirements/spec doc file path. Repeatable.",
    )
    p_prepare.add_argument("--prompt-out", default="llm_tool_materials/generated_prompt.md", help="Output prompt file path")
    p_prepare.set_defaults(func=cmd_prepare)

    p_plan = subparsers.add_parser(
        "plan-prompt",
        parents=[common],
        help="Use planner LLM to generate a module-specific test-generation prompt",
    )
    p_plan.add_argument("--planner-template", default=None, help="Optional planner template file path")
    p_plan.add_argument("--language", default="python", help="Code language label in fenced block")
    p_plan.add_argument("--coverage-target", default="100%", help="Coverage target text for prompt")
    p_plan.add_argument(
        "--requirements-file",
        action="append",
        default=[],
        help="Optional requirements/spec doc file path. Repeatable.",
    )
    p_plan.add_argument("--plan-out", default="llm_tool_materials/llm_plan_generated.md", help="Planner raw output path")
    p_plan.add_argument("--prompt-out", default="llm_tool_materials/generated_prompt_from_plan.md", help="Output final test-generation prompt path")
    p_plan.add_argument("--env-file", default=".env", help="Path to .env file")
    p_plan.add_argument("--planner-api-key", default=None, help="Planner API key override")
    p_plan.add_argument("--planner-base-url", default=None, help="Planner base URL or full /chat/completions endpoint")
    p_plan.add_argument("--planner-model", default=None, help="Planner model override")
    p_plan.add_argument("--planner-system-prompt", default=None, help="Optional planner system prompt")
    p_plan.add_argument("--temperature", type=float, default=0.1, help="Planner sampling temperature")
    p_plan.add_argument("--max-tokens", type=int, default=4096, help="Optional max_tokens for planner output")
    p_plan.add_argument("--timeout-seconds", type=int, default=180, help="Planner HTTP timeout seconds")
    p_plan.set_defaults(func=cmd_plan_prompt)

    p_build = subparsers.add_parser("build-tests", parents=[common], help="Generate pytest file from LLM output markdown/json")
    p_build.add_argument("--llm-output", required=True, help="LLM output file path (markdown or raw json)")
    p_build.add_argument("--test-out", default="tests/test_generated_pipeline.py", help="Generated pytest file path")
    p_build.set_defaults(func=cmd_build_tests)

    p_generate = subparsers.add_parser("generate", help="Call LLM API from prompt file and save raw output")
    p_generate.add_argument("--prompt-in", required=True, help="Prompt input file path")
    p_generate.add_argument("--llm-output", default="llm_tool_materials/llm_output_generated.md", help="LLM raw output file path")
    p_generate.add_argument("--env-file", default=".env", help="Path to .env file")
    p_generate.add_argument("--api-key", default=None, help="API key override (higher priority than .env)")
    p_generate.add_argument("--base-url", default=None, help="Base URL or full /chat/completions endpoint")
    p_generate.add_argument("--model", default=None, help="Model name override")
    p_generate.add_argument("--system-prompt", default=None, help="Optional system prompt")
    p_generate.add_argument("--temperature", type=float, default=0.2, help="Sampling temperature")
    p_generate.add_argument("--max-tokens", type=int, default=None, help="Optional max_tokens for generation")
    p_generate.add_argument("--timeout-seconds", type=int, default=120, help="HTTP timeout seconds")
    p_generate.set_defaults(func=cmd_generate)

    p_metrics = subparsers.add_parser(
        "measure-metrics",
        parents=[common],
        help="Run V4-Lite white-box metrics (statement/branch + condition/path/d-u lite)",
    )
    p_metrics.add_argument(
        "--test-target",
        action="append",
        default=[],
        help="Pytest target path/nodeid. Repeatable, e.g. --test-target tests/test_x.py",
    )
    p_metrics.add_argument(
        "--pytest-args",
        nargs=argparse.REMAINDER,
        default=["-v"],
        help="Extra pytest args for coverage run, e.g. --pytest-args -q",
    )
    p_metrics.add_argument("--timeout-seconds", type=int, default=300, help="Timeout for each pytest subprocess run")
    p_metrics.add_argument(
        "--path-max-tests",
        type=int,
        default=80,
        help="Max collected test nodeids sampled for path-lite signatures",
    )
    p_metrics.add_argument(
        "--metrics-json-out",
        default="llm_tool_materials/metrics_v4_lite.json",
        help="Output JSON metrics file path",
    )
    p_metrics.add_argument(
        "--metrics-md-out",
        default="llm_tool_materials/metrics_v4_lite.md",
        help="Output Markdown metrics summary path",
    )
    p_metrics.set_defaults(func=cmd_measure_metrics)

    p_compare = subparsers.add_parser(
        "compare-metrics",
        help="Compare two V4-Lite metrics JSON files and generate a markdown table",
    )
    p_compare.add_argument("--left-json", required=True, help="Left metrics JSON path")
    p_compare.add_argument("--left-name", default="AI", help="Left side display name")
    p_compare.add_argument("--right-json", required=True, help="Right metrics JSON path")
    p_compare.add_argument("--right-name", default="Manual", help="Right side display name")
    p_compare.add_argument(
        "--out-md",
        default="llm_tool_materials/metrics_compare_v4_lite.md",
        help="Comparison markdown output path",
    )
    p_compare.add_argument(
        "--out-json",
        default="llm_tool_materials/metrics_compare_v4_lite.json",
        help="Comparison JSON output path",
    )
    p_compare.set_defaults(func=cmd_compare_metrics)

    p_run = subparsers.add_parser("run", parents=[common], help="Run prepare + build-tests (+ pytest optional)")
    p_run.add_argument("--template", default=None, help="Optional template file path")
    p_run.add_argument("--language", default="python", help="Code language label in fenced block")
    p_run.add_argument("--coverage-target", default="100%", help="Coverage target text for prompt")
    p_run.add_argument(
        "--requirements-file",
        action="append",
        default=[],
        help="Optional requirements/spec doc file path. Repeatable.",
    )
    p_run.add_argument("--prompt-out", default="llm_tool_materials/generated_prompt.md", help="Output prompt file path")
    p_run.add_argument("--auto-llm", action="store_true", help="Call LLM automatically after prompt generation")
    p_run.add_argument("--env-file", default=".env", help="Path to .env file")
    p_run.add_argument("--api-key", default=None, help="API key override (higher priority than .env)")
    p_run.add_argument("--base-url", default=None, help="Base URL or full /chat/completions endpoint")
    p_run.add_argument("--model", default=None, help="Model name override")
    p_run.add_argument("--system-prompt", default=None, help="Optional system prompt")
    p_run.add_argument("--temperature", type=float, default=0.2, help="Sampling temperature")
    p_run.add_argument("--max-tokens", type=int, default=None, help="Optional max_tokens for generation")
    p_run.add_argument("--timeout-seconds", type=int, default=120, help="HTTP timeout seconds")
    p_run.add_argument("--llm-output", default=None, help="LLM output file path (optional)")
    p_run.add_argument("--test-out", default="tests/test_generated_pipeline.py", help="Generated pytest file path")
    p_run.add_argument("--run-pytest", action="store_true", help="Run pytest after generating test file")
    p_run.add_argument(
        "--pytest-args",
        nargs=argparse.REMAINDER,
        default=["-v"],
        help="Extra pytest args, e.g. --pytest-args -q",
    )
    p_run.set_defaults(func=cmd_run)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        raise
