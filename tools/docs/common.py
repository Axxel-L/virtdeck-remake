"""Shared helpers for the documentation tooling."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DOCS_ROOT = REPO_ROOT / "docs"
ARCHIVE_ROOT = DOCS_ROOT / "archive"

SKIP_PARTS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".ruff_cache",
    ".pytest_cache",
    "build",
}
SKIP_PREFIXES = ("docs/context/", "docs/archive/")

HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
LINK_RE = re.compile(r"\]\(([^)]+)\)")


def rel(path: Path) -> str:
    try:
        return Path(path).resolve().relative_to(REPO_ROOT).as_posix()
    except ValueError:
        return Path(path).as_posix()


def iter_markdown(root: Path, *, include_archive: bool = False):
    root = Path(root)
    if root.is_file():
        yield root
        return
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in {".md", ".markdown"}:
            continue
        relpath = rel(path)
        if set(Path(relpath).parts) & SKIP_PARTS:
            continue
        if not include_archive and relpath.startswith(SKIP_PREFIXES):
            continue
        yield path


def read_text(path: Path) -> str:
    return Path(path).read_text(encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    Path(path).write_text(text, encoding="utf-8")


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def normalize(text: str) -> str:
    """Collapse insignificant whitespace so formatting-only edits hash the same."""
    out: list[str] = []
    blank = False
    for line in text.splitlines():
        line = line.rstrip()
        if not line:
            if not blank:
                out.append("")
            blank = True
            continue
        out.append(line)
        blank = False
    return "\n".join(out).strip()


def headings(text: str):
    """Yield (line_index, level, title) for headings outside fenced code blocks."""
    in_fence = False
    fence = ""
    for index, line in enumerate(text.splitlines()):
        fence_match = FENCE_RE.match(line)
        if fence_match:
            token = fence_match.group(1)
            if not in_fence:
                in_fence, fence = True, token
            elif token == fence:
                in_fence, fence = False, ""
            continue
        if in_fence:
            continue
        heading = HEADING_RE.match(line)
        if heading:
            yield index, len(heading.group(1)), heading.group(2)


def sections(text: str):
    """Yield (start, end, level, title); `end` is exclusive."""
    found = list(headings(text))
    lines = text.splitlines()
    for position, (line, level, title) in enumerate(found):
        end = found[position + 1][0] if position + 1 < len(found) else len(lines)
        yield line, end, level, title


def find_section(text: str, query: str):
    """Return the first section whose title contains `query` (case-insensitive)."""
    needle = query.strip().lower()
    for start, end, level, title in sections(text):
        if needle in title.lower():
            return start, end, level, title
    return None


def split_lines(text: str) -> list[str]:
    return text.splitlines()
