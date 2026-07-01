"""
FR 1.0 — 需求导入（框架实现：CSV、JSON 与纯文本行解析）。

组员可扩展：stdin、多 sheet Excel、API 等。
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

from autotest_design.models.requirements_model import RawRequirement


def load_requirements_from_csv(path: Path) -> list[RawRequirement]:
    path = Path(path)
    rows: list[RawRequirement] = []
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rid = (row.get("id") or row.get("ID") or "").strip()
            text = (row.get("text") or row.get("description") or "").strip()
            if not rid and not text:
                continue
            if not rid:
                rid = f"ROW-{len(rows)+1}"
            rows.append(
                RawRequirement(
                    id=rid,
                    text=text,
                    source=f"csv:{path}",
                    metadata={k: v for k, v in row.items() if k not in ("id", "ID", "text", "description")},
                )
            )
    return rows


def load_requirements_from_json(path: Path) -> list[RawRequirement]:
    """从 JSON 文件加载需求，支持 {"requirements": [...]} 或直接数组格式。"""
    path = Path(path)
    data = json.loads(path.read_text(encoding="utf-8"))
    reqs = data.get("requirements", data) if isinstance(data, dict) else data
    rows: list[RawRequirement] = []
    for i, item in enumerate(reqs):
        if not isinstance(item, dict):
            continue
        rid = (item.get("id") or "").strip()
        text = (item.get("text") or "").strip()
        if not rid and not text:
            continue
        if not rid:
            rid = f"REQ-{i+1:03d}"
        rows.append(
            RawRequirement(
                id=rid,
                text=text,
                source=f"json:{path}",
                metadata={k: v for k, v in item.items() if k not in ("id", "text")},
            )
        )
    return rows


def load_requirements_from_text_file(path: Path) -> list[RawRequirement]:
    """将非空行解析为 REQ-xxx: 文本 或整行作为一条需求。"""
    path = Path(path)
    lines = path.read_text(encoding="utf-8").splitlines()
    out: list[RawRequirement] = []
    for i, line in enumerate(lines):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if ":" in s:
            rid, rest = s.split(":", 1)
            rid = rid.strip()
            text = rest.strip()
        else:
            rid = f"LINE-{i+1}"
            text = s
        out.append(RawRequirement(id=rid, text=text, source=f"text:{path}"))
    return out
