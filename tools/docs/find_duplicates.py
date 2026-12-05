"""Detect duplicate documents with SHA-256 over normalized content.

Formatting-only differences (trailing spaces, blank-line runs) collapse to the
same hash, so the report catches copy-paste docs, not incidental whitespace.

Examples:
    python3 -m tools.docs.find_duplicates docs
    python3 -m tools.docs.find_duplicates . --json --fail-on-dupes
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

from tools.docs.common import REPO_ROOT, iter_markdown, normalize, read_text, rel, sha256


def collect(paths: list[Path]) -> dict[str, list[tuple[Path, int, str]]]:
    groups: dict[str, list[tuple[Path, int, str]]] = defaultdict(list)
    seen: set[Path] = set()
    for root in paths:
        for path in iter_markdown(root):
            resolved = path.resolve()
            if resolved in seen:
                continue
            seen.add(resolved)
            text = read_text(path)
            digest = sha256(normalize(text))
            groups[digest].append((path, len(text.encode("utf-8")), sha256(text)))
    return groups


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="*", type=Path, default=[REPO_ROOT])
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--fail-on-dupes", action="store_true")
    parser.add_argument("--min-bytes", type=int, default=1)
    args = parser.parse_args(argv)

    groups = collect(args.paths or [REPO_ROOT])
    duplicates = [
        entries
        for entries in groups.values()
        if len(entries) > 1 and sum(size for _, size, _ in entries) >= args.min_bytes
    ]
    duplicates.sort(key=lambda entries: sum(size for _, size, _ in entries), reverse=True)

    wasted = sum(sum(size for _, size, _ in entries) - max(size for _, size, _ in entries)
                 for entries in duplicates)

    if args.json:
        payload = [
            [
                {"path": rel(path), "bytes": size, "sha256": exact}
                for path, size, exact in entries
            ]
            for entries in duplicates
        ]
        print(json.dumps({"groups": payload, "wasted_bytes": wasted}, indent=2))
    else:
        if not duplicates:
            print("no duplicates found")
        for entries in duplicates:
            print(f"duplicate group ({len(entries)} files):")
            for path, size, exact in entries:
                print(f"  {size:>8}  {exact[:12]}  {rel(path)}")
        if duplicates:
            print(f"\n{wasted} bytes duplicated across {len(duplicates)} group(s)")

    return 1 if args.fail_on_dupes and duplicates else 0


if __name__ == "__main__":
    raise SystemExit(main())
