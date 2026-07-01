"""
在禁用 setuptools 自动加载 pytest 插件的前提下运行测试，避免与本机全局 web3 等包冲突。

用法（在 ass2 目录下）: python scripts/run_tests.py
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("PYTEST_DISABLE_PLUGIN_AUTOLOAD", "1")

import pytest

_ROOT = Path(__file__).resolve().parents[1]

if __name__ == "__main__":
    sys.exit(pytest.main([str(_ROOT / "tests"), "-v"]))
