# AI brief — VirtDeck brand kit, rounded surfaces, release workflow

You are an autonomous coding agent working in the **VirtDeck Remake**
repository. Read this brief end-to-end, then read `AGENTS.md` and the canonical
docs before touching code. This brief is the task, not an optional suggestion.

## 1. Repository facts (verify them first)

- Python 3.10+ / PySide6 desktop client for Proxmox VE and Proxmox Backup
  Server. No web server, no Rust rewrite, no architecture rewrite.
- Branch model: **`main` is stable**, **`dev` is the development branch**.
  Work lands on `dev`; tags are cut from `main` after a release merge.
- Version line: **`0.1.0-dev`** (PEP 440 `0.1.0.dev0`). The old 3.x history is
  archived; do not “restore” 3.1.2.
- Read first: `AGENTS.md`, `docs/README.md`, `docs/RELEASE_PROCESS.md`,
  `docs/THEMES.md`, `docs/BUILD_MACOS.md`, `docs/REBUILD_PLAN.md`, `README.md`.
- Use `.venv/bin/python` for the app/tests; `uv` only to regenerate
  `uv.lock`; `tools/docs` scripts are stdlib-only and may use `python3`.
- Tests run offscreen (`tests/conftest.py`). In some shells this machine’s
  `.venv` cannot initialize any Qt QPA plugin (known environment issue, not a
  code failure). Use a GUI terminal or CI; never claim a test passed if it did
  not run.

## 2. Current visual system (do not rediscover from scratch)

- Tokens + global QSS: `virtdeck/ui/theme.py` (`Color`, `SPACING`, `RADIUS`,
  `font_px`, `_build_qss`). The scales are **gated**:
  - `tests/ui/test_theme_scale.py`: spacing only
    `{0,1,2,3,4,6,8,12,16,24}`; radius only values in `RADIUS`; font sizes
    only the role sizes; no `10px`/`11px` literals; no `color: white`.
  - `tests/ui/test_theme_engine.py`: WCAG contrast (4.5:1 text, 3:1 dim),
    Breeze palette exactness, dot geometry.
- Icons: HeroIcons v2.2.0 (MIT) under `virtdeck/ui/icons/heroicons/`.
  `virtdeck/ui/icons.py` now renders correctly on HiDPI: paint into the whole
  device rect, **then** call `setDevicePixelRatio`; the status dot is ~10.5% of
  the viewBox; disabled icons are explicitly faded. Do not regress this.
- Brand kit to replace/refresh:
  - `virtdeck/ui/brand_assets/`: `icon-{light,dark}.svg`,
    `lockup-{light,dark}.svg`, `mark-{light,dark,mono,mono-white}.svg`,
    `tray-{ok,error,offline,update}-{light,dark}[-compact].svg`.
  - `virtdeck/ui/brand.py`: `BrandWidget` in the toolbar, window icon, tray.
  - `packaging/virtdeck.icns`, `packaging/virtdeck.ico`;
    `scripts/make_macos_icon.py` regenerates the `.icns`.
  - `virtdeck/ui/about_dialog.py`: text-only “About”, no brand banner; it lists
    `github.com/mcluremail/virtdeck` as **Source** even though the remake lives
    at `Axxel-L/virtdeck-remake`. Keep upstream attribution in README/LICENSE,
    but make the Source row point at the remake.
- Shell: light macOS palette, white sidebar, segmented tabs, empty states with
  an icon halo and a primary action, inline tasks empty state, quiet status bar.
  Current radii are mostly 8–10. The user explicitly wants **clearly rounded
  borders**.
- Motion: `virtdeck/ui/motion.py` (velocity-aware springs, reduced motion /
  reduced transparency), used by `notification.py` and `command_palette.py`.
  Keep it; do not add a motion library.
- Design bar: Apple-style restraint — hierarchy from size/weight/leading,
  materials and depth through surface tokens, feedback on pointer-down,
  reduced-motion/transparency fallbacks. True “Liquid Glass” is native
  AppKit/SwiftUI and is **out of scope**; approximate with Qt surfaces.

## 3. Mission A — new logos and banners

Redo the brand; this is a redesign, not a small tweak.

**Creative direction**
- “VirtDeck” = virtual machines + deck. The mark should read as stacked
  panels/cards, a layered deck, or a V built from layered planes.
- Avoid generic cloud/server icons, Proxmox/KDE trademarks, and imitations of
  other products. Two-tone maximum, flat/vector, works at 16 px.
- Align with the light macOS palette (one system-blue accent, one warm accent);
  provide light and dark variants with enough contrast.

**Deliverables**
- App icon tile (macOS squircle), 1024 master, legible at 16/32/64/128/512.
- Horizontal lockup (mark + “VirtDeck” wordmark), light/dark.
- Monochrome mark and mono-white mark.
- Tray states: ok/error/offline/update, normal + compact.
- README banner (1280×320 or 1280×640) and an About-dialog hero/banner
  (≈520×140). Commit the SVG/PNG under `docs/assets/` or
  `virtdeck/ui/brand_assets/` and reference it from the README and About.
- Regenerate `packaging/virtdeck.icns` (see `scripts/make_macos_icon.py`) and
  add/refresh the `.ico` used by the Windows spec (add a small script if none).
- Update `brand.py` and `about_dialog.py` call sites; preserve the public
  functions (`render_pixmap`, `lockup_pixmap`, `make_logo_icon`,
  `tray_icon`, `make_brand_widget`) or update every caller and test.

**Technical rules**
- Pure SVG with a clean viewBox; convert the wordmark to paths (no external
  fonts); no embedded raster, no network assets.
- Render brand pixmaps with the same HiDPI trap as the icons: paint into the
  full device rect, then tag `devicePixelRatio`. For `QIcon`, provide multiple
  sizes/densities so the tray and the 44px toolbar lockup stay crisp.
- `scripts/make_macos_icon.py` currently creates a `QGuiApplication`, which
  fails in this headless shell. Refactor it to render with `QImage` +
  `QPainter` + `QSvgRenderer` (no QPA), or document that it must run in a GUI
  terminal/CI.
- Extend `tests/ui/test_brand.py`: every variant exists, aspect ratio is
  preserved, no null/zero-size pixmap, tray states resolve, lockup height is
  respected. Update `docs/THIRD-PARTY-NOTICES.md` if a new font/asset is used.

**Acceptance**
- `packaging/virtdeck.icns` and `.ico` regenerate from the committed source.
- App/tray/window icons are crisp on Retina; lockup fits the toolbar; About
  banner renders; light/dark variants are both present; no call site breaks.

## 4. Mission B — clearly rounded surfaces

Audit every `border-radius` in `theme.py` and inline styles, then unify.

- Proposed scale: controls 8–10, cards/dialogs/popovers 12, large panels 16,
  tooltips 8, tree/table selection 8. Add `RADIUS["XL2"] = 12` and/or
  `RADIUS["XXL"] = 16` only if you also update the scale gate
  (`tests/ui/test_theme_scale.py`); never sprinkle raw radii.
- Apply consistently to: main content panels, sidebar, cards (`metricCard`,
  `cardList`), inputs/combos/buttons, menus/tooltips, tab bar + tab pills,
  table headers/cells, empty states, dialogs.
- Verify the radius actually paints: QWidget subclasses may need
  `WA_StyledBackground`; table viewports may need a wrapper; popups may need a
  translucent/frameless window to avoid square corners. Do not clip content.
- Keep spacing/radius/type gates, WCAG contrast, light/dark themes, RTL, and
  font scaling. Do not introduce square-cornered cards, inputs, or dialogs.

**Acceptance**
- Screenshots (light + dark) of the main window, a dialog, a menu and the tasks
  dock show deliberate, consistent rounding; no square corners; gates green.

## 5. Mission C — fix the release workflow

Verified on 2026-12-06; treat these as the known defects, then re-audit.

1. **CI does not run on `dev`.** `ci.yml` and `docs.yml` trigger only on
   `push: branches: [main]`. Add `dev` so development pushes are tested.
2. **No version/tag gate.** `release.yml` builds on any `v*` tag without
   checking that the tag matches `pyproject.toml` / `__init__.py`. Add a
   check (normalize `-dev` ↔ `.dev0`, accept `v0.1.0-dev` vs `0.1.0.dev0`)
   and fail the release on mismatch.
3. **macOS codesign fails on extended attributes.** `scripts/build_macos.sh`
   produced: `resource fork, Finder information, or similar detritus not
   allowed` from `codesign`. Run `xattr -cr "$APP"` before signing, then
   `codesign --verify --deep --strict --verbose=2 "$APP"`. (Ad-hoc signing
   worked locally only after `xattr -cr`.)
4. **The signing certificate is never imported.** `release.yml` sets
   `MACOS_SIGN_IDENTITY`, but the runner has no matching identity in its
   keychain. Import a base64 `.p12` secret into a temporary keychain
   (`security create-keychain`, `import`, `set-key-partition-list`) before
   `build_macos.sh`, or explicitly skip signing when the secret is absent.
   Never print secrets. Keep notarization optional and secret-gated.
5. **Prerelease flag missing.** For tags containing `-`, set
   `prerelease: ${{ contains(github.ref_name, '-') }}` on the GitHub Release.
6. **Workflow LOC budget.** `scripts/check_release.py` caps all workflows at
   **250 LOC**; current total is **227**. Keep additions compact (prefer a
   few `run:` lines over new jobs) or raise the budget with a written
   rationale and update the test.
7. **Dispatch semantics.** `workflow_dispatch` should build artifacts without
   creating a release; tags create the release. Verify Linux/Windows/macOS
   PyInstaller spec paths and artifact names (`packaging/virtdeck-*.spec`).
8. **Docs.** Update `docs/RELEASE_PROCESS.md` for the `dev`/`main` model,
   pre-release versions, certificate import, and the tag/version gate.
9. **Release checks.** `python3 scripts/check_release.py` must stay green
   (it now accepts `0.1.0-dev` in the README marker). Add a unit test for the
   version normalizer if you change it.

**Acceptance**
- A `v0.1.0-dev` tag on `main` produces wheel/sdist, Linux, Windows and macOS
  artifacts, a GitHub prerelease with checksums, and fails early on a version
  mismatch. A `dev` push runs lint/tests/smoke/release-checks.

## 6. Non-goals and guardrails

- No Rust/Tauri/QML rewrite, no architecture change, no new network in tests.
- Do not change PVE/PBS API behavior or i18n keys; if a new `tr()` string is
  added, update all five JSONs (`ru`, `ar`, `zh`, `fr`, `es`) and bump
  `_I18N_VERSION`.
- Do not weaken the scale/contrast gates to make a change fit.
- Do not commit or push unless the user asks. When asked, use grouped commits
  with `type: summary` (lowercase) and keep `main` stable.

## 7. Verification

```bash
.venv/bin/ruff check virtdeck tests tools
QT_QPA_PLATFORM=offscreen .venv/bin/python -m pytest -q          # full gate
QT_QPA_PLATFORM=offscreen .venv/bin/python -m virtdeck --smoke
python3 scripts/check_release.py
```

Also:
- Render the full icon set at 16/24/32/64/128/512 and inspect it.
- Build the macOS app (`scripts/build_macos.sh`), sign it the way CI will, and
  screenshot the main window, a dialog, the About box and the tray menu.
- If the local Qt QPA plugin cannot start, state it and rely on CI; never
  fabricate a pass.

## 8. Final report

Return: what changed (files), how the new brand reads at 16 px, which radii
were unified, the release workflow diff, tests/commands run (with real
results), screenshots, and any residual risk (notarization secrets,
platform-only QSS behavior, workflow LOC budget).
