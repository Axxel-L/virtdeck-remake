"""Move historical documents into `docs/archive/` and keep links working.

The archive is intentionally *out* of the default AI context: the entries are
still in the repo, but `AGENTS.md` and `docs/README.md` only point at the
"current" surfaces. Re-running is safe; already-archived files are skipped.

Examples:
    python3 -m tools.docs.archive_docs --dry-run
    python3 -m tools.docs.archive_docs
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path

from tools.docs.common import (
    ARCHIVE_ROOT,
    DOCS_ROOT,
    LINK_RE,
    REPO_ROOT,
    iter_markdown,
    read_text,
    rel,
    sha256,
    write_text,
)
from tools.docs.find_duplicates import collect

CATEGORIES: dict[str, list[str]] = {
    "audits": ["AUDIT_*.md"],
    "reports": ["REPORT_*.md"],
    "notes": ["FIRST_RUN_ISSUES.md", "FleetHealtChatGPT.md", "PROXCENTER_IDEAS.md"],
}
LEGACY_FILES = ["CHANGELOG.md", "ROADMAP.md", "FEATURES_BACKLOG.md"]


@dataclass
class Move:
    old: Path
    new: Path
    base_dir: Path


def plan_moves() -> list[Move]:
    moves: list[Move] = []
    for category, patterns in CATEGORIES.items():
        destination = ARCHIVE_ROOT / category
        for pattern in patterns:
            for source in sorted(DOCS_ROOT.glob(pattern)):
                # AUDIT_PROCESS.md is the living methodology, not a historical report.
                if source.name == "AUDIT_PROCESS.md":
                    continue
                if source.is_file() and ARCHIVE_ROOT not in source.parents:
                    moves.append(Move(source, destination / source.name, source.parent))
    legacy = ARCHIVE_ROOT / "legacy"
    for name in LEGACY_FILES:
        source = REPO_ROOT / name
        if source.is_file():
            target = legacy / f"{source.stem}.full{source.suffix}"
            # Never overwrite an existing archive copy with the compact root file.
            if not target.exists():
                moves.append(Move(source, target, source.parent))
    return moves


def move_file(move: Move, dry_run: bool) -> bool:
    if move.new.exists():
        same = sha256(move.old.read_text(encoding="utf-8")) == sha256(
            move.new.read_text(encoding="utf-8")
        )
        if same:
            if not dry_run:
                move.old.unlink()
            return True
        print(f"  skip (target exists, different content): {rel(move.old)}", file=sys.stderr)
        return False
    print(f"  {rel(move.old)} -> {rel(move.new)}")
    if not dry_run:
        move.new.parent.mkdir(parents=True, exist_ok=True)
        move.old.replace(move.new)
    return True


def rewrite_links(text: str, base_dir: Path, current_dir: Path, moved: dict[Path, Path]) -> str:
    def replace(match: re.Match[str]) -> str:
        target = match.group(1).strip()
        if target.startswith(("http://", "https://", "#", "mailto:")):
            return match.group(0)
        path_part, separator, anchor = target.partition("#")
        if not path_part:
            return match.group(0)
        resolved = (base_dir / path_part).resolve()
        destination = moved.get(resolved)
        if not destination:
            return match.group(0)
        relative = os.path.relpath(destination, current_dir).replace(os.sep, "/")
        return f"]({relative}{separator}{anchor})"

    return LINK_RE.sub(replace, text)


def refresh_links(moves: list[Move]) -> None:
    moved = {move.old.resolve(): move.new.resolve() for move in moves}
    if not moved:
        return

    for move in moves:
        if not move.new.exists():
            continue
        text = read_text(move.new)
        text = rewrite_links(text, move.base_dir, move.new.parent, moved)
        for old, new in moved.items():
            text = text.replace(rel(old), rel(new))
        write_text(move.new, text)

    for path in iter_markdown(REPO_ROOT, include_archive=True):
        if any(path.resolve() == move.new.resolve() for move in moves):
            continue
        text = read_text(path)
        updated = rewrite_links(text, path.parent, path.parent, moved)
        for old, new in moved.items():
            updated = updated.replace(rel(old), rel(new))
        if updated != text:
            write_text(path, updated)


def source_of(category: str, path: Path) -> str:
    if category == "legacy":
        return path.name.replace(".full", "")
    return f"docs/{path.name}"


def write_index() -> None:
    rows: list[tuple[str, str, int, str]] = []
    for category in [*CATEGORIES, "legacy"]:
        folder = ARCHIVE_ROOT / category
        if not folder.is_dir():
            continue
        for path in sorted(folder.glob("*.md")):
            rows.append(
                (
                    category,
                    source_of(category, path),
                    path.stat().st_size,
                    sha256(path.read_text(encoding="utf-8")),
                )
            )

    header = [
        "# Archive",
        "",
        "Historical audits, reports and full-length docs. They are kept for the",
        "record and excluded from the default AI context — read them only when a",
        "current doc links here. Paths in archived files may predate a move.",
        "",
        "| Collection | File | Original | Bytes | SHA-256 |",
        "| --- | --- | --- | --- | --- |",
    ]
    body: list[str] = []
    for category, source, size, digest in rows:
        original = Path(source)
        filename = original.name if category != "legacy" else f"{original.stem}.full{original.suffix}"
        body.append(f"| {category} | `{filename}` | `{source}` | {size} | `{digest[:12]}` |")
    write_text(ARCHIVE_ROOT / "README.md", "\n".join(header + body) + "\n")

    manifest = [
        {"category": category, "source": source, "bytes": size, "sha256": digest}
        for category, source, size, digest in rows
    ]
    write_text(ARCHIVE_ROOT / "manifest.json", json.dumps(manifest, indent=2) + "\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    moves = plan_moves()

    duplicates = collect([DOCS_ROOT])
    dup_groups = [entries for entries in duplicates.values() if len(entries) > 1]
    if dup_groups:
        print(f"warning: {len(dup_groups)} duplicate group(s) in docs before archiving",
              file=sys.stderr)

    performed: list[Move] = []
    print("archiving historical docs" if moves else "nothing to archive")
    for move in moves:
        if move_file(move, args.dry_run):
            performed.append(move)

    if not args.dry_run:
        refresh_links(performed)
        write_index()
        print(f"archived {len(performed)} file(s); index written to docs/archive/README.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
