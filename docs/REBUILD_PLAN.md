# VirtDeck v2 rebuild plan

This repository already contains the full 3.1.2 implementation (~40k LOC in
`virtdeck/`, ~26k in `tests/`). The rebuild therefore reuses the proven
provider/domain/backend layers and concentrates on the three deliverables:
macOS packaging, the HeroIcons migration, and compact workflows. Rewriting the
Qt UI 1:1 is explicitly out of scope.

## Reuse vs rewrite

| Area | Decision | Why |
|---|---|---|
| `provider/`, `plugins/` | Reuse | The `DataProvider` seam and `create_provider` dispatch are already correct and tested. |
| `domain/`, `config.py`, workers | Reuse (fix config path precedence) | Pure logic/contracts; tests act as behavioral specs. |
| `ui/mainwindow.py`, tree, detail | Wrap, do not port | Add the smoke construction path; no visual rewrite. |
| `ui/icons.py`, `icons_pack/` | Replace | HeroIcons v2 with theme tinting, DPR-aware cache, `IconName`. |
| Packaging | Add macOS, keep Windows, add Linux tarball/wheel | PyInstaller spec + `.icns` + CI. |
| Workflows | Replace | 676 LOC → compact CI/release; drop `repo-packages`. |
| `scripts/check_release.py` | Update | It encoded the old five-version matrix and upstream GPG/site infra. |

## File-by-file change list

- `virtdeck/main.py` — argparse (`--smoke`, `--version`), offscreen smoke path.
- `virtdeck/ui/mainwindow.py` — `smoke=True` skips initial refresh/timers.
- `virtdeck/config.py` — explicit `XDG_CONFIG_HOME` wins on every platform
  (tests stay isolated); macOS default remains
  `~/Library/Application Support/virtdeck`.
- `virtdeck/ui/icons.py` — HeroIcons renderer: `currentColor` substitution,
  `QSvgRenderer` at `size * dpr`, cache per
  `(name, variant, color, size, dpr)`, `IconName`, `icon()`, compatibility
  `get_icon()` with status dot, `reset_icons()`.
- `virtdeck/ui/icons/heroicons/` — vendored HeroIcons 2.2.0 (outline/solid/mini)
  plus `manifest.json`; `icons_pack/` removed.
- `virtdeck/ui/mainwindow.py` — tray uses the brand monogram (HeroIcons has no
  logo).
- `tests/ui/test_heroicons.py` — asset coverage, tinting, cache, DPR, disabled.
- `tests/ui/test_icon_language.py` — rewritten for the tinted HeroIcons layer.
- `tests/ui/test_icon_pack.py` — removed with the old pack.
- `tests/ui/test_theme_engine.py` — icon assertions now use `IconName`.
- `packaging/virtdeck-macos.spec`, `packaging/virtdeck.icns`,
  `scripts/build_macos.sh`, `scripts/make_macos_icon.py`,
  `docs/BUILD_MACOS.md` — macOS build.
- `packaging/virtdeck-win.spec` — vendors HeroIcons data.
- `.github/workflows/ci.yml`, `.github/workflows/release.yml` — compact
  pipelines; `.github/workflows/repo-packages.yml` moved out of CI.
- `packaging/repo/build_repo_packages.sh` — manual, out-of-band package repo
  builder (not a workflow).
- `docs/THIRD-PARTY-NOTICES.md` — HeroIcons MIT notice.
- `README.md` — platform/feature summary, attribution, install/build links.
- `scripts/check_release.py` — repo-appropriate invariants (version parity,
  i18n parity, CI edge coverage, no upstream infra).

## Phases and status

| Phase | Scope | Status |
|---|---|---|
| 0 | Audit, plan, `--smoke`, config path fix | done |
| 1 | Core skeleton (entry, config, provider, domains) | reused, smoke-verified |
| 2 | Main UI (tree/detail/palette/search) | reused, smoke-verified |
| 3 | VM/CT lifecycle | reused, existing tests |
| 4 | PBS + Fleet Health | reused, existing tests |
| 5 | HeroIcons + theme + i18n | done |
| 6 | Packaging + compact workflows + docs | done |

## Decisions and ambiguities

- **HeroIcons color token.** Upstream `tailwindlabs/heroicons` raw SVGs in the
  v2.2.0 tree use `#0F172A` rather than `currentColor`. Vendored files are
  normalized to `currentColor` (color token only; no path changes) so the
  renderer implements the documented substitution step.
- **App logo.** HeroIcons has no brand mark; the existing VirtDeck monogram in
  `virtdeck/ui/brand.py` is retained for the window/tray and documented as the
  single icon exception.
- **CI matrix edges.** Tests run on 3.10 and 3.13 (the floor and the newest
  supported interpreter) while the package still declares 3.10–3.14.
  `check_release.py` was updated to accept an edge-subset matrix instead of
  demanding all five versions.
- **No upstream infrastructure.** `repo.mclure.ru`, the upstream GPG key and
  the site checks were removed from CI. `repo-packages.yml` is preserved as a
  manual script under `packaging/repo/`.
- **Versioning.** The rebuild starts the `0.1.0-dev` line; release
  artifacts use PEP 440 `0.1.0.dev0` metadata and are tagged on `main`,
  not from `dev`.

## Gates

Each phase ends with:

```bash
.venv/bin/ruff check virtdeck tests tools
QT_QPA_PLATFORM=offscreen .venv/bin/python -m pytest -q
QT_QPA_PLATFORM=offscreen .venv/bin/python -m virtdeck --smoke
python3 scripts/check_release.py
```

## Evidence (Apple M3, macOS)

| Check | Result |
|---|---|
| `ruff check virtdeck tests tools` | all checks passed |
| `pytest -q -n auto` | 1799 passed, 2 skipped (~26 s) |
| `python -m virtdeck --smoke` | exit 0 |
| `scripts/build_macos.sh` | `dist/VirtDeck.app` built (~40 s) |
| bundled `VirtDeck.app/Contents/MacOS/virtdeck --smoke` | exit 0 |
| `plutil -lint` on `Info.plist` | OK |
| `python3 scripts/check_release.py` | all checks passed |
| workflow LOC | 227 (budget 250) |
| wheel contents | 144 HeroIcons SVGs + manifest + 5 i18n JSONs |

The GUI launch on an Apple Silicon Mac is the remaining manual acceptance
step; the bundle and its embedded data are verified by the bundled smoke run.
