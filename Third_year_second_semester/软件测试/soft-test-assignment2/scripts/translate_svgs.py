"""Translate Chinese text in PlantUML SVG files under docs/reports/pic/."""

from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PIC_DIR = ROOT / "docs" / "reports" / "pic"
STRINGS_FILE = ROOT / "scripts" / "_svg_strings.json"
MAP_FILE = ROOT / "scripts" / "_svg_translations.json"

CJK_RE = re.compile(r"[\u4e00-\u9fff]")
TEXT_RE = re.compile(r"(<text\b[^>]*>)([^<]*)(</text>)")


def collect_strings() -> list[str]:
    texts: set[str] = set()
    for path in sorted(PIC_DIR.glob("pic*.svg")):
        content = path.read_text(encoding="utf-8")
        for match in TEXT_RE.finditer(content):
            decoded = html.unescape(match.group(2))
            if CJK_RE.search(decoded):
                texts.add(decoded)
    return sorted(texts)


def build_translation_map(strings: list[str]) -> dict[str, str]:
    if not MAP_FILE.exists():
        raise RuntimeError(f"Translation map not found: {MAP_FILE}")

    mapping = json.loads(MAP_FILE.read_text(encoding="utf-8"))
    missing = [s for s in strings if s not in mapping]
    if missing:
        raise RuntimeError(f"Missing translations for {len(missing)} strings: {missing[:5]}")
    return mapping


def estimate_text_length(text: str, font_size: str | None) -> str:
    size = float(font_size) if font_size else 14.0
    factor = 0.52 * size
    return f"{max(len(text) * factor, 24):.4f}".rstrip("0").rstrip(".")


def translate_svg(content: str, mapping: dict[str, str]) -> str:
    def repl(match: re.Match[str]) -> str:
        prefix, body, suffix = match.group(1), match.group(2), match.group(3)
        decoded = html.unescape(body)
        translated = mapping.get(decoded, decoded)
        if translated == decoded:
            return match.group(0)

        escaped = html.escape(translated, quote=False)
        size_match = re.search(r'font-size="([^"]+)"', prefix)
        new_len = estimate_text_length(translated, size_match.group(1) if size_match else None)
        if 'textLength="' in prefix:
            prefix = re.sub(r'textLength="[^"]*"', f'textLength="{new_len}"', prefix)
        return f"{prefix}{escaped}{suffix}"

    return TEXT_RE.sub(repl, content)


def main() -> None:
    strings = collect_strings()
    STRINGS_FILE.write_text(json.dumps(strings, ensure_ascii=False, indent=2), encoding="utf-8")
    mapping = build_translation_map(strings)

    updated = 0
    for path in sorted(PIC_DIR.glob("pic*.svg")):
        original = path.read_text(encoding="utf-8")
        translated = translate_svg(original, mapping)
        if translated != original:
            path.write_text(translated, encoding="utf-8")
            updated += 1

    print(f"Translated {updated} SVG files using {len(mapping)} string mappings.")


if __name__ == "__main__":
    main()
