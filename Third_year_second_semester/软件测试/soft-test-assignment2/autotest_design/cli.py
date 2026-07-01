"""
命令行入口（框架）：run 子命令演示端到端占位流程。
"""

from __future__ import annotations

import argparse
from pathlib import Path

from autotest_design import __version__
from autotest_design.pipeline.orchestrator import run_pipeline


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="autotest_design", description="AutoTestDesign — 作业2 工具框架")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="从需求文件跑通占位流水线并导出 JSON/CSV")
    r.add_argument("--input", "-i", type=Path, required=True, help="CSV 或 .txt 需求文件")
    r.add_argument("--out", "-o", type=Path, default=Path("out"), help="输出目录")
    r.add_argument("--name", "-n", default="suite", help="套件名称（文件名前缀）")
    r.add_argument("--no-llm", action="store_true", help="禁用 LLM 增强，使用规则回退")

    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.cmd == "run":
        use_llm = not args.no_llm
        out = run_pipeline(args.input, args.out, suite_name=args.name, use_llm=use_llm)
        print(f"OK: wrote {out}")
        return 0
    return 1
