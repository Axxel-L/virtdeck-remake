"""Canonical, whitespace-free Markdown tables.

Rewrites padded tables into compact pipe tables (`| a | b |`), preserves
column alignment, and drops columns that are empty in every row. Fenced code
blocks are left untouched.

Examples:
    python3 -m tools.docs.compact_tables docs/*.md --check
    python3 -m tools.docs.compact_tables docs/*.md --write
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from tools.docs.common import FENCE_RE, read_text, rel, write_text

SEPARATOR_RE = re.compile(r"^:?-{1,}:?$")
CELL_SPLIT_RE = re.compile(r"(?<!\\)\|")


def split_row(line: str) -> list[str]:
    row = line.strip()
    if row.startswith("|"):
        row = row[1:]
    if row.endswith("|"):
        row = row[:-1]
    return [cell.strip() for cell in CELL_SPLIT_RE.split(row)]


def parse_separator(line: str) -> list[str] | None:
    cells = split_row(line)
    if not cells or not all(SEPARATOR_RE.match(cell.replace(" ", "")) for cell in cells):
        return None
    return cells


def alignment(cell: str) -> str:
    cell = cell.replace(" ", "")
    left = cell.startswith(":")
    right = cell.endswith(":")
    if left and right:
        return ":---:"
    if left:
        return ":---"
    if right:
        return "---:"
    return "---"


def is_table_start(lines: list[str], index: int) -> bool:
    if index + 1 >= len(lines) or "|" not in lines[index]:
        return False
    return parse_separator(lines[index + 1]) is not None


def compact_table(header: list[str], separators: list[str], rows: list[list[str]]):
    width = max(len(header), len(separators), *(len(row) for row in rows))
    padded_header = header + [""] * (width - len(header))
    padded_seps = separators + ["---"] * (width - len(separators))
    padded_rows = [row + [""] * (width - len(row)) for row in rows]

    keep = [
        column
        for column in range(width)
        if padded_header[column] or any(row[column] for row in padded_rows)
    ]
    if not keep:
        keep = list(range(width))

    def render(cells: list[str]) -> str:
        return "|" + "|".join(f" {cells[column]} " if cells[column] else "" for column in keep) + "|"

    separator = "|" + "|".join(alignment(padded_seps[c]) for c in keep) + "|"
    output = [render(padded_header), separator]
    output.extend(render(row) for row in padded_rows)
    return output


def compact_markdown(text: str) -> tuple[str, int, int]:
    lines = text.splitlines()
    output: list[str] = []
    changed_tables = 0
    index = 0
    in_fence = False
    fence = ""

    while index < len(lines):
        line = lines[index]
        fence_match = FENCE_RE.match(line)
        if fence_match:
            token = fence_match.group(1)
            if not in_fence:
                in_fence, fence = True, token
            elif token == fence:
                in_fence, fence = False, ""
            output.append(line)
            index += 1
            continue

        if not in_fence and is_table_start(lines, index):
            separators = parse_separator(lines[index + 1])
            header = split_row(line)
            rows: list[list[str]] = []
            cursor = index + 2
            while cursor < len(lines):
                candidate = lines[cursor]
                if not candidate.strip() or "|" not in candidate:
                    break
                if candidate.lstrip().startswith("#") or FENCE_RE.match(candidate):
                    break
                rows.append(split_row(candidate))
                cursor += 1
            compact = compact_table(header, separators or [], rows)
            original = lines[index:cursor]
            # Only rewrite when it actually saves bytes; already-tight tables stay as-is.
            if len("\n".join(compact)) < len("\n".join(original)):
                output.extend(compact)
                changed_tables += 1
            else:
                output.extend(original)
            index = cursor
            continue

        output.append(line)
        index += 1

    new_text = "\n".join(output)
    if text.endswith("\n"):
        new_text += "\n"
    return new_text, changed_tables, len(text) - len(new_text)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--write", action="store_true", help="rewrite files in place")
    parser.add_argument("--check", action="store_true", help="exit 1 if a table would change")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args(argv)

    failures = 0
    for path in args.paths:
        text = read_text(path)
        new_text, tables, saved = compact_markdown(text)
        if tables:
            failures += 1
            if not args.quiet:
                print(f"{rel(path)}: {tables} table(s), {saved} chars saved")
            if args.write:
                write_text(path, new_text)
    if not args.quiet:
        print(f"done: {failures} file(s) with compactable tables")
    return 1 if args.check and failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
