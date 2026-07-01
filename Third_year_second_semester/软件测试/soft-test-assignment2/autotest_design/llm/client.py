"""LLM client — calls OpenAI-compatible chat completions API."""

from __future__ import annotations

import json
import socket
import time
import urllib.request
import urllib.error
from typing import Optional

from .config import LLMConfig
from .json_parse import extract_first_json_block
from .logger import logger, LogCategory, LogLevel


class LLMClient:
    """Thin wrapper around an OpenAI-compatible /v1/chat/completions endpoint."""

    def __init__(self, config: LLMConfig, timeout: int = 300):
        self.config = config
        self.timeout = timeout

    def chat(self, system: str, user: str, temperature: float = 0.3, max_tokens: int = 4096) -> str:
        """Send a chat completion request and return the assistant message text."""
        # 记录请求
        request_id = logger.log_llm_request(
            model=self.config.model,
            system_prompt=system,
            user_prompt=user,
            temperature=temperature,
        )

        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]
        payload = {
            "model": self.config.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        url = self.config.base_url.rstrip("/") + "/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.config.api_key}",
        }

        req = urllib.request.Request(
            url,
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers=headers,
            method="POST",
        )

        start_time = time.time()

        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                body = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            duration_ms = (time.time() - start_time) * 1000
            detail = e.read().decode("utf-8", errors="replace")
            error_msg = f"LLM API HTTP {e.code}: {detail}"
            logger.log_llm_error(
                request_id=request_id,
                model=self.config.model,
                error=error_msg,
                duration_ms=duration_ms,
            )
            raise RuntimeError(error_msg) from e
        except urllib.error.URLError as e:
            duration_ms = (time.time() - start_time) * 1000
            error_msg = f"LLM API connection error: {e.reason}"
            logger.log_llm_error(
                request_id=request_id,
                model=self.config.model,
                error=error_msg,
                duration_ms=duration_ms,
            )
            raise RuntimeError(error_msg) from e
        except socket.timeout as e:
            duration_ms = (time.time() - start_time) * 1000
            error_msg = f"LLM API timeout after {self.timeout}s"
            logger.log_llm_error(
                request_id=request_id,
                model=self.config.model,
                error=error_msg,
                duration_ms=duration_ms,
            )
            raise RuntimeError(error_msg) from e
        except TimeoutError as e:
            duration_ms = (time.time() - start_time) * 1000
            error_msg = f"LLM API timeout after {self.timeout}s: {e}"
            logger.log_llm_error(
                request_id=request_id,
                model=self.config.model,
                error=error_msg,
                duration_ms=duration_ms,
            )
            raise RuntimeError(error_msg) from e

        duration_ms = (time.time() - start_time) * 1000

        try:
            content = body["choices"][0]["message"]["content"]
            # 提取 token 使用量（如果可用）
            tokens_used = None
            if "usage" in body:
                tokens_used = body["usage"].get("total_tokens")

            # 记录响应
            logger.log_llm_response(
                request_id=request_id,
                model=self.config.model,
                response_preview=content,
                duration_ms=duration_ms,
                tokens_used=tokens_used,
            )

            return content
        except (KeyError, IndexError) as e:
            error_msg = f"Unexpected LLM response format: {body}"
            logger.log_llm_error(
                request_id=request_id,
                model=self.config.model,
                error=error_msg,
                duration_ms=duration_ms,
            )
            raise RuntimeError(error_msg) from e

    def chat_json(self, system: str, user: str, temperature: float = 0.3, max_tokens: int = 4096) -> dict | list:
        """Send a chat request and parse the response as JSON.

        Tries ``extract_first_json_block`` first; falls back to ``json.loads``.
        Raises ``ValueError`` if neither works.
        """
        raw = self.chat(system, user, temperature=temperature, max_tokens=max_tokens)
        parsed = extract_first_json_block(raw)
        if parsed is not None:
            return parsed
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            raise ValueError(f"LLM response is not valid JSON:\n{raw[:500]}")