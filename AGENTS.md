# AGENTS.md

VirtDeck is a **Python 3.10+ / PySide6 desktop client for Proxmox VE (PVE) and
Proxmox Backup Server (PBS)**: one window, multi-cluster monitoring and VM/CT
management, no web server. Development version **0.1.0-dev** (`pyproject.toml`
and `virtdeck/__init__.py`; PEP 440 `0.1.0.dev0`). GPL-3.0.

This is the entry point for AI agents. Use progressive disclosure: read this
file, then `docs/README.md`, then only the canonical doc the task needs.

## Golden rules

- Python 3.10+; `pyproject.toml` is the dependency source of truth.
- App/test interpreter: `.venv/bin/python` (not `uv run`; `uv` only regenerates
  `uv.lock`). The `tools/docs` scripts are stdlib-only and may use `python3`.
- Gates before a commit: `ruff check virtdeck tests tools` and `pytest -q`
  (Qt runs offscreen, set by `tests/conftest.py`).
- Code comments explain *why* or a trap, never *what*.
- Do not commit unless the user asks.
- Do not edit `docs/archive/` except to reconstitute history.

## Commands

| Task | Command |
|---|---|
| Install (Python) | `pip install -e .[dev,novnc]` (or `uv sync`) |
| Run app | `.venv/bin/python -m virtdeck` or `./run` |
| All tests | `.venv/bin/python -m pytest -q` (~15 min) |
| One test | `.venv/bin/python -m pytest tests/backend/test_x.py::test_y -q` |
| Lint | `.venv/bin/ruff check virtdeck tests tools` |
| Release doc checks | `python3 scripts/check_release.py` |
| Install JS tooling | `bun install` |
| Context snapshot (lean) | `bun run context` → `docs/context/virtdeck-context.xml` |
| Context snapshot (full) | `bun run context:full` (adds tests, uncompressed) |
| Structural search | `bun run search -- -p '<pattern>' -l python` |
| Project rules scan | `bun run scan` |
| Doc outline/slice | `bun run docs:slice -- <file> --list` |
| Compact tables | `bun run docs:tables -- docs/*.md --write` |
| Duplicate docs | `bun run docs:dupes` |

Structural rules live in `tools/ast-grep/rules/` (raw `requests` calls,
`time.sleep` in UI paths) and are warnings, not hard gates.

## Repository map

| Path | Role |
|---|---|
| `virtdeck/ui/` | Qt widgets/dialogs; may use backend, never the PVE API directly |
| `virtdeck/backend/` | Worker layer; talks to providers, no Qt object access |
| `virtdeck/provider/` | DataProvider seam: `ProxmoxProvider`, session, typed API mixins |
| `virtdeck/domain/` | Typed domain models (VM, node, storage, task, ...) |
| `virtdeck/plugins/` | Plugin registry + provider plugins (`create_provider`) |
| `virtdeck/fleet/` | Fleet Health: collectors, drift, runway, sprawl |
| `virtdeck/pbs/` | Proxmox Backup Server client/provider/workers |
| `tests/` | Zone-mirrored tests (`backend/`, `ui/`, `provider/`, `pbs/`, ...) |
| `scripts/` | Release checks, perf session, icon preview |
| `tools/` | i18n hygiene + AI/docs tooling (`tools/docs/`, `tools/ast-grep/`) |
| `docs/` | Current docs; historical material in `docs/archive/` |

## Architecture in one screen

Layers: **UI → backend workers → DataProvider → PVE/PBS**. Core/domain does not
depend on Qt; UI does not depend on the Proxmox API. Swapping sources is the
point: `provider.DataProvider` is a `Protocol` (`virtdeck/provider/_provider.py`)
and `plugins.create_provider(cfg)` dispatches on `cfg["type"]` (`pve` by default,
`pbs` next). Full rationale: `ARCHITECTURE.md`.

## Conventions and traps

**Workers / threads** (`backend/`, `ui/api/`)
- New PVE/PBS request goes through `create_provider(cfg)` (or
  `build_requests_session(cfg)` for raw requests), never bare `requests`.
- Close providers/sessions in `finally`.
- Wrap every `signals.*.emit()` in `try/except RuntimeError` (the widget may be gone).
- No Qt object access from a background thread.
- Size timeouts to the operation (clone ≠ snapshot).

**UI**
- A new tree object kind must be wired in three places: tree, search, detail.
- Use `TabIndex`, never raw tab indices.
- Windows with heavy children (`QWebEngineView`) set `WA_DeleteOnClose`.

**Config / DB**
- `sqlite` access goes through `_DB_LOCK` (`virtdeck/config.py`).
- New export/import fields go in `_ALLOWED_IMPORT_FIELDS` plus a roundtrip test.

**i18n**
- Every new `tr("...")` goes into all five translation JSONs at once
  (`ru`, `ar`, `zh`, `fr`, `es`; English is the in-code reference).
- Bump `_I18N_VERSION` when dictionaries change; parity is checked by
  `scripts/check_release.py`.

**Performance**
- Keep heavy imports (`requests`, `pyqtgraph`) lazy/local, not top-level.
- Build UI in chunks; do not populate everything in `__init__`.

**External API**
- Verify path, method and parameters against PVE/PBS docs or `apidoc.js` before
  coding. Never write endpoints from memory. When unsure of server behavior,
  read the source/apidoc, not empirical guesses.

**Dependencies**
- Pin with a short "why" comment next to the pin; run `uv lock` in the same commit.

## Testing

- Tests mirror code zones; Qt tests use `pytest-qt` + offscreen.
- Every bugfix needs a regression test whose name describes the scenario.
- The autouse `_isolate_xdg` fixture redirects `XDG_*` into tmp; do not hardcode
  user-profile paths.
- No real network: fake providers/monkeypatch; socket tests only on localhost.

## Task workflow

1. Pick or add an id (`B<n>` / `F<n>`) in `FEATURES_BACKLOG.md` or `ROADMAP.md`
   before writing code.
2. Split large features into stages; keep each commit a working unit.
3. Gates green, then commit (`type: summary`, lowercase).
4. Releases follow `docs/RELEASE_PROCESS.md` (version in `pyproject.toml` **and**
   `virtdeck/__init__.py`, changelog entry on top, tag).

## Documentation and token economy

- Index: `docs/README.md`.
- Canonical, read on demand: `README.md`, `ARCHITECTURE.md`, `VISION.md`,
  `docs/DEV_PROCESS.md`, `docs/AUDIT_PROCESS.md`, `docs/RELEASE_PROCESS.md`,
  `docs/FEATURES.md`, `docs/THEMES.md`.
- Compact root history: `CHANGELOG.md`, `ROADMAP.md`, `FEATURES_BACKLOG.md`.
  Full versions: `docs/archive/legacy/*.full.md`.
- `docs/archive/` (audits, reports, notes) is out of the default AI context.
  Do not load it unless the task is about history or a current doc links there.
- When editing docs: run `docs:tables` for real savings and `docs:dupes` before
  adding a new doc.

## Generated / local-only

- `docs/context/` (repomix snapshot), `node_modules/`, `.bun/` are gitignored.
- `docs/archive/manifest.json` records archived files with SHA-256.
