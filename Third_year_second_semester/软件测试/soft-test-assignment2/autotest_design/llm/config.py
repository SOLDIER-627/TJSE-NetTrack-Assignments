"""LLM configuration — reads .env and resolves API settings."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class LLMConfig:
    api_key: str
    base_url: str
    model: str


def _parse_dotenv(path: str | Path | None = None) -> dict[str, str]:
    """Read a .env file into a dict. Skips comments and blank lines."""
    env: dict[str, str] = {}
    if path is None:
        path = Path(__file__).resolve().parents[2] / ".env"
    path = Path(path)
    if not path.exists():
        return env
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env


def resolve_llm_config(dotenv_path: str | Path | None = None) -> Optional[LLMConfig]:
    """Resolve LLM config from .env file and environment variables.

    Priority: environment variable > .env file value.
    Returns None if no API key is found (signals fallback to rule-based mode).
    """
    dotenv = _parse_dotenv(dotenv_path)

    def _get(key: str) -> str | None:
        return os.environ.get(key) or dotenv.get(key)

    api_key = _get("LLM_API_KEY") or _get("OPENAI_API_KEY")
    if not api_key:
        return None

    base_url = (
        _get("LLM_BASE_URL")
        or _get("OPENAI_BASE_URL")
        or "https://api.openai.com/v1"
    )
    model = _get("LLM_MODEL") or _get("OPENAI_MODEL") or "gpt-4o"

    return LLMConfig(api_key=api_key, base_url=base_url, model=model)
