"""Repository writing rules: no em or en dash anywhere, and Markdown list items end without a full stop."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKIP_DIRS = {
    ".git",
    ".venv",
    "node_modules",
    "dist",
    "data",
    "__pycache__",
    ".ruff_cache",
    ".mypy_cache",
    "test-results",
}
TEXT_SUFFIXES = {
    ".py",
    ".md",
    ".ts",
    ".tsx",
    ".css",
    ".json",
    ".toml",
    ".yml",
    ".yaml",
    ".html",
    ".txt",
    ".example",
    "",
}
FORBIDDEN = (chr(0x2014), chr(0x2013))
LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+\.)\s+\S")


def text_files() -> list[Path]:
    found = []
    for path in ROOT.rglob("*"):
        if any(part in SKIP_DIRS for part in path.relative_to(ROOT).parts):
            continue
        if path.is_file() and path.suffix in TEXT_SUFFIXES and path.name != "uv.lock":
            found.append(path)
    return found


def test_no_em_or_en_dash_anywhere():
    offenders = [
        str(path.relative_to(ROOT))
        for path in text_files()
        if any(mark in path.read_text(encoding="utf-8", errors="ignore") for mark in FORBIDDEN)
    ]
    assert offenders == []


def test_markdown_list_items_have_no_closing_full_stop():
    offenders = []
    for path in text_files():
        if path.suffix != ".md":
            continue
        in_code = False
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if line.strip().startswith("```"):
                in_code = not in_code
            if (
                not in_code
                and LIST_ITEM.match(line)
                and line.rstrip().endswith(".")
                and not line.rstrip().endswith("...")
            ):
                offenders.append(f"{path.relative_to(ROOT)}:{number}")
    assert offenders == []
