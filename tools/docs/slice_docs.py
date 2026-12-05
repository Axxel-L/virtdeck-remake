"""Outline and slice Markdown documents by heading.

Examples:
    python3 -m tools.docs.slice_docs CHANGELOG.md --list
    python3 -m tools.docs.slice_docs ROADMAP.md --section "v3.5"
    python3 -m tools.docs.slice_docs ROADMAP.md --from "v4.0" --to "v5.0"
    python3 -m tools.docs.slice_docs docs/DEV_PROCESS.md --digest
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from tools.docs.common import find_section, read_text, rel, sections, split_lines, write_text


def outline(text: str) -> str:
    lines: list[str] = []
    total = len(split_lines(text))
    for start, end, level, title in sections(text):
        span = end - start
        lines.append(f"L{start + 1:>4}-{min(end, total):<4} {span:>4} lines  {'#' * level} {title}")
    return "\n".join(lines)


def slice_text(text: str, start: int, end: int) -> str:
    return "\n".join(split_lines(text)[start:end]).rstrip() + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--list", "--outline", dest="list_only", action="store_true")
    parser.add_argument("--digest", action="store_true", help="outline plus a size summary")
    parser.add_argument("--section", help="emit one section by title substring")
    parser.add_argument("--from", dest="from_title", help="start heading (inclusive)")
    parser.add_argument("--to", dest="to_title", help="end heading (exclusive)")
    parser.add_argument("--output", "-o", type=Path)
    args = parser.parse_args(argv)

    text = read_text(args.path)

    if args.list_only or args.digest:
        body = outline(text)
        if args.digest:
            body += (
                f"\n\nfile: {rel(args.path)}"
                f"\nlines: {len(split_lines(text))}"
                f"\nbytes: {len(text.encode('utf-8'))}"
                f"\nsections: {len(list(sections(text)))}"
            )
        print(body)
        if args.output:
            write_text(args.output, body + "\n")
        return 0

    start, end = 0, len(split_lines(text))
    if args.section:
        match = find_section(text, args.section)
        if not match:
            print(f"section not found: {args.section}", file=sys.stderr)
            return 2
        start, end = match[0], match[1]
    if args.from_title:
        match = find_section(text, args.from_title)
        if not match:
            print(f"start heading not found: {args.from_title}", file=sys.stderr)
            return 2
        start = match[0]
    if args.to_title:
        match = find_section(text, args.to_title)
        if not match:
            print(f"end heading not found: {args.to_title}", file=sys.stderr)
            return 2
        end = match[0]

    if end < start:
        print("end heading is before start heading", file=sys.stderr)
        return 2

    result = slice_text(text, start, end)
    if args.output:
        write_text(args.output, result)
    else:
        sys.stdout.write(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
