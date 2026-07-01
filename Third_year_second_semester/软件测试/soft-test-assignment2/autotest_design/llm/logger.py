"""
LLM 日志模块 — 记录 LLM API 调用和后端请求。

日志存储在内存中，同时写入项目目录下的 .log 文件，用于调试和监控。
"""

from __future__ import annotations

import json
import threading
import time
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import Optional
from enum import Enum

# 日志文件路径：项目根目录下的 llm.log
_LOG_FILE = Path(__file__).resolve().parents[2] / "llm.log"


class LogCategory(str, Enum):
    """日志类别。"""
    LLM_REQUEST = "llm_request"
    LLM_RESPONSE = "llm_response"
    LLM_ERROR = "llm_error"
    API_REQUEST = "api_request"
    API_RESPONSE = "api_response"
    PIPELINE = "pipeline"
    SYSTEM = "system"


class LogLevel(str, Enum):
    """日志级别。"""
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


@dataclass
class LogEntry:
    """单条日志记录。"""
    timestamp: str
    category: LogCategory
    level: LogLevel
    message: str
    duration_ms: Optional[float] = None
    model: Optional[str] = None
    tokens_used: Optional[int] = None
    request_id: Optional[str] = None
    details: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "timestamp": self.timestamp,
            "category": self.category.value,
            "level": self.level.value,
            "message": self.message,
            "duration_ms": self.duration_ms,
            "model": self.model,
            "tokens_used": self.tokens_used,
            "request_id": self.request_id,
            "details": self.details,
        }


class LLMLogger:
    """
    LLM 日志管理器。

    线程安全的内存日志存储，支持按类别/级别过滤查询。
    """

    _instance: Optional["LLMLogger"] = None
    _lock = threading.Lock()

    def __new__(cls) -> "LLMLogger":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._logs: list[LogEntry] = []
                    cls._instance._max_logs = 1000
                    cls._instance._request_counter = 0
                    cls._instance._file_lock = threading.Lock()
        return cls._instance

    def _write_to_file(self, entry: LogEntry) -> None:
        """将日志写入文件。"""
        try:
            with self._file_lock:
                with open(_LOG_FILE, "a", encoding="utf-8") as f:
                    line = json.dumps(entry.to_dict(), ensure_ascii=False)
                    f.write(line + "\n")
        except Exception as e:
            # 写入失败不影响主流程
            pass

    def _generate_request_id(self) -> str:
        """生成请求 ID。"""
        self._request_counter += 1
        return f"req_{int(time.time() * 1000)}_{self._request_counter}"

    def log(
        self,
        category: LogCategory,
        level: LogLevel,
        message: str,
        duration_ms: Optional[float] = None,
        model: Optional[str] = None,
        tokens_used: Optional[int] = None,
        request_id: Optional[str] = None,
        details: Optional[dict] = None,
    ) -> str:
        """
        记录一条日志。

        Returns:
            request_id: 可用于关联后续日志
        """
        entry = LogEntry(
            timestamp=datetime.now().isoformat(),
            category=category,
            level=level,
            message=message,
            duration_ms=duration_ms,
            model=model,
            tokens_used=tokens_used,
            request_id=request_id or self._generate_request_id(),
            details=details or {},
        )

        with self._lock:
            self._logs.append(entry)
            # 超过最大数量时删除旧日志
            if len(self._logs) > self._max_logs:
                self._logs = self._logs[-self._max_logs:]

        # 写入文件
        self._write_to_file(entry)

        return entry.request_id

    def log_llm_request(
        self,
        model: str,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.3,
    ) -> str:
        """记录 LLM 请求。"""
        # 截断过长的提示词
        system_preview = system_prompt[:200] + "..." if len(system_prompt) > 200 else system_prompt
        user_preview = user_prompt[:500] + "..." if len(user_prompt) > 500 else user_prompt

        return self.log(
            category=LogCategory.LLM_REQUEST,
            level=LogLevel.INFO,
            message=f"LLM 请求: model={model}, temperature={temperature}",
            model=model,
            details={
                "system_prompt_preview": system_preview,
                "user_prompt_preview": user_preview,
                "system_prompt_length": len(system_prompt),
                "user_prompt_length": len(user_prompt),
            },
        )

    def log_llm_response(
        self,
        request_id: str,
        model: str,
        response_preview: str,
        duration_ms: float,
        tokens_used: Optional[int] = None,
    ) -> None:
        """记录 LLM 响应。"""
        preview = response_preview[:500] + "..." if len(response_preview) > 500 else response_preview

        self.log(
            category=LogCategory.LLM_RESPONSE,
            level=LogLevel.INFO,
            message=f"LLM 响应: model={model}, 耗时={duration_ms:.0f}ms",
            request_id=request_id,
            model=model,
            duration_ms=duration_ms,
            tokens_used=tokens_used,
            details={
                "response_preview": preview,
                "response_length": len(response_preview),
            },
        )

    def log_llm_error(
        self,
        request_id: str,
        model: str,
        error: str,
        duration_ms: Optional[float] = None,
    ) -> None:
        """记录 LLM 错误。"""
        self.log(
            category=LogCategory.LLM_ERROR,
            level=LogLevel.ERROR,
            message=f"LLM 错误: {error}",
            request_id=request_id,
            model=model,
            duration_ms=duration_ms,
            details={"error": error},
        )

    def log_pipeline_step(
        self,
        step: str,
        status: str,
        details: Optional[dict] = None,
    ) -> None:
        """记录流水线步骤。"""
        self.log(
            category=LogCategory.PIPELINE,
            level=LogLevel.INFO,
            message=f"流水线: {step} - {status}",
            details=details or {},
        )

    def log_api_request(
        self,
        method: str,
        path: str,
        client_ip: Optional[str] = None,
    ) -> str:
        """记录 API 请求。"""
        return self.log(
            category=LogCategory.API_REQUEST,
            level=LogLevel.INFO,
            message=f"API 请求: {method} {path}",
            details={"method": method, "path": path, "client_ip": client_ip},
        )

    def log_api_response(
        self,
        request_id: str,
        status_code: int,
        duration_ms: float,
    ) -> None:
        """记录 API 响应。"""
        level = LogLevel.INFO if status_code < 400 else LogLevel.WARNING
        self.log(
            category=LogCategory.API_RESPONSE,
            level=level,
            message=f"API 响应: status={status_code}, 耗时={duration_ms:.0f}ms",
            request_id=request_id,
            duration_ms=duration_ms,
            details={"status_code": status_code},
        )

    def get_logs(
        self,
        category: Optional[LogCategory] = None,
        level: Optional[LogLevel] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict]:
        """
        查询日志。

        Args:
            category: 按类别过滤
            level: 按级别过滤
            limit: 返回数量限制
            offset: 偏移量

        Returns:
            日志列表（最新的在前）
        """
        with self._lock:
            logs = list(self._logs)

        # 过滤
        if category:
            logs = [l for l in logs if l.category == category]
        if level:
            logs = [l for l in logs if l.level == level]

        # 排序（最新在前）并分页
        logs = logs[::-1]
        logs = logs[offset:offset + limit]

        return [l.to_dict() for l in logs]

    def get_stats(self) -> dict:
        """获取日志统计。"""
        with self._lock:
            logs = list(self._logs)

        stats = {
            "total_logs": len(logs),
            "by_category": {},
            "by_level": {},
            "llm_requests": 0,
            "llm_errors": 0,
            "avg_llm_duration_ms": 0,
        }

        llm_durations = []

        for log in logs:
            # 按类别统计
            cat = log.category.value
            stats["by_category"][cat] = stats["by_category"].get(cat, 0) + 1

            # 按级别统计
            lvl = log.level.value
            stats["by_level"][lvl] = stats["by_level"].get(lvl, 0) + 1

            # LLM 统计
            if log.category == LogCategory.LLM_REQUEST:
                stats["llm_requests"] += 1
            elif log.category == LogCategory.LLM_ERROR:
                stats["llm_errors"] += 1
            elif log.category == LogCategory.LLM_RESPONSE and log.duration_ms:
                llm_durations.append(log.duration_ms)

        if llm_durations:
            stats["avg_llm_duration_ms"] = sum(llm_durations) / len(llm_durations)

        return stats

    def clear(self) -> None:
        """清空日志。"""
        with self._lock:
            self._logs.clear()


# 全局日志实例
logger = LLMLogger()
