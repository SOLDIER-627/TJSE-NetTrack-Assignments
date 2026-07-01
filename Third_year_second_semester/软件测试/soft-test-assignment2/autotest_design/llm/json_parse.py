"""JSON extraction utilities — parse JSON from LLM markdown responses."""

from __future__ import annotations

import json
import re
from typing import Optional


def extract_first_json_block(text: str) -> Optional[dict | list]:
    """Extract the first ```json ... ``` code block from *text* and parse it.

    Returns the parsed object, or ``None`` if no block is found or parsing fails.
    """
    pattern = r"```(?:json)?\s*\n?(.*?)```"
    m = re.search(pattern, text, re.DOTALL)
    if not m:
        return None
    candidate = m.group(1).strip()
    return _safe_json_loads(candidate)


def _safe_json_loads(s: str) -> Optional[dict | list]:
    """Try ``json.loads``; on failure, try ``parse_json_like_payload``."""
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        return parse_json_like_payload(s)


def parse_json_like_payload(text: str) -> Optional[dict | list]:
    """Best-effort parse of JSON-like text that may have trailing commas or comments.

    Handles common LLM output issues:
    - Trailing commas before ``]`` or ``}``
    - Single-quoted strings
    - ``//`` comments
    """
    cleaned = text.strip()
    # Remove // comments
    cleaned = re.sub(r"//[^\n]*", "", cleaned)
    # Remove trailing commas before } or ]
    cleaned = re.sub(r",\s*([}\]])", r"\1", cleaned)
    # Replace single quotes with double quotes (naive, but works for simple cases)
    # Only if the string doesn't already have balanced double quotes
    if '"""' not in cleaned:
        cleaned = cleaned.replace("'", '"')

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return None
