# Changelog

> Token-light changelog. The archived full history is frozen at v3.1.2 in
> [`docs/archive/legacy/CHANGELOG.full.md`](docs/archive/legacy/CHANGELOG.full.md).
> This file keeps full notes for the 3.1 line and v3.0.0, indexes the rest, and
> is where new releases are appended.

## v0.1.0-dev — rebuild line

The project starts a new `0.x` line. The previous 3.x implementation and its
full history stay archived in
[`docs/archive/legacy/CHANGELOG.full.md`](docs/archive/legacy/CHANGELOG.full.md);
`main` remains the stable baseline and `dev` carries the rebuild work.

**New features**
- HiDPI-safe HeroIcons rendering: the DPR is tagged after painting, so Retina screens get the whole glyph instead of a clipped fragment; the status dot follows the 24px viewBox and disabled icons are actually dimmed.
- Apple-inspired light theme and shell: macOS palette, tighter typography hierarchy, segmented tabs, quieter tables, a distinct sidebar, and empty states with an icon halo and a primary action.
- Interruptible spring motion for toast entrances and the command palette, with reduced-motion and reduced-transparency fallbacks read from macOS or `VIRTDECK_REDUCE_*`.

**Internal**
- Version reset to `0.1.0-dev` (PEP 440 `0.1.0.dev0`), separate `dev`/`main` branch model, and release checks that accept pre-release markers.

## v3.1.2 — the filled cards are visible again

**Bug fixes**
- Host and VM pages no longer show the loading skeleton instead of the summary cards. The DELIGHT-10 skeleton page was inserted between the text label and the cards in the detail info stack, but the show/refresh call sites kept the pre-insert page order: hosts flipped to the skeleton right after the cards were filled, and a VM showed the skeleton forever after its detail data arrived — header, tabs and graphs were fine while the info area looked empty (live repro on PVE 7.4, cluster and standalone). Page indices are now named constants used at every call site, and the card-fill flows have regression coverage (they had none).
- Double-clicking a PBS datastore row opens the datastore view: the handler declared the tree-widget signature while QTableWidget passes a single argument, so every double-click raised a TypeError (broken since the project rename).
- A failed VM detail request (unreachable host, bad token) is logged as a warning with the VMID and node instead of a debug line — the card flow has no other failure indication, so the trace must be visible at the default stderr level.

## v3.1.1 — nothing left running behind a closed window (crash fixes)

**Bug fixes**
- Closing the window while a VM action, refresh or PBS request is still in flight no longer risks a delayed crash (surfaced on CI as a segmentation fault, see the release-delta audit addendum): in-flight workers are disconnected from the UI at teardown — their late replies become no-ops while the poll itself keeps running harmlessly — and no new worker is started after the window is gone.
- The same crash class is closed at the other end: the tree filter, row hover, table autofit guard and command palette pin their Python wrappers for the C++ object's lifetime, so an event filter can never fire on a garbage-collected wrapper (a second CI signature was a re-entered dead tree filter handler).
- The test suite gained a permanent guard that fails any test leaving a QThreadPool worker running — the leaker is named where it leaks, not three tests later. The three leaks that made CI segfault (an unattended GAP-6 flight polling for 600 s, a real PBS request against a fake host, a real update-check HTTPS request started by a singleShot that outlived its test) are fixed at the source; suite coverage is unchanged (1774 tests).

## v3.1.0 — one interface language: theme engine v2, brand icon layer, live tree filter

**New features**
- Theme engine v2: the QPalette is rebuilt from theme tokens on every activation — native painting (tree branch/indent selection, text selection, combo popups) follows the theme instead of showing system blue; spacing/radius/type scales replace per-surface magic numbers, and the whole UI scales with the system font (the application font is no longer pinned to 14px; text never goes below 12px); a font-change watcher rebuilds the stylesheet live (docs/THEMES.md)
- Brand icon layer: ~50 builtin icons are one shape language (filled brand bodies + white glyphs + status dot) colored through 7 new ICON_* theme tokens — the same hues in every theme; a theme can mute the layer to monochrome or override icons entirely (S2/Д5)
- Live tree filter (GAP-7): Ctrl+F or the search box above the tree matches display name, VMID, node and the info line, case-insensitive; parents of matches stay visible as containers; the expansion snapshot is restored when the filter is cleared; Esc clears, and a jump from global search bypasses the filter
- One empty-state primitive everywhere (Д6): global search, command palette, tasks dock, Fleet Health and the PBS panel show icon + title + hint with the next step instead of bare column headers; the detail panel shows a structural skeleton of the future page while loading (Д7) instead of a text label + a second spinner
- Task navigation (GAP-11): double-click a task in the dock to select the affected VM (or its node) in the tree
- Disabled actions explain themselves (GAP-10): grayed-out palette rows and context-menu items carry a reason ("VM is not running", "A template cannot be migrated"); the command palette shows them instead of hiding
- Dynamic action labels (U18/U14): "Delete template" for templates; templates surface their real actions (clone, convert, delete) in the palette
- Locale-aware dates and plurals (Д12/U30): timestamps in tasks, snapshots, backups and token expiry follow the interface language (QLocale); plural-aware counts ("1 узел / 2 узла / 5 узлов"); module-level label tables retranslate on language switch without a restart (U31)

**Bug fixes**
- trust_ssl truth (stage 3): the UI showed "trusted" for hosts that were in fact verified strictly (the backend default is False) — the host card, edit dialog and add form now reflect the real verify behavior
- An unreachable node's tooltip starts with WHY it is unreachable (U10) instead of a bare "CPU: 0% RAM: 0%"
- A second click while a VM action is still in flight no longer sends a duplicate worker that PVE rejects with a confusing "already running" (GAP-6)
- The status bar "Hosts: ok/total" denominator is the configured hosts, not the ones that happened to answer (L3); an empty application stays silent instead of showing "0/0" noise (U5); the "when did the data last arrive" stamp is explicit (U8/GAP-4)
- Fleet Health no longer claims "No issues found" when some clusters returned incomplete data (DELIGHT-3) and never reads zero targets as a clean bill of health (U6)
- PBS datastore usage is derived from confirmed used/total when a PBS build omits the precomputed ratio (D1) — confirmed numbers no longer degrade to dashes; byte columns use one unit per column (A10), and failed status calls render dashes, not fake zeros
- Auto-refresh pauses after one notification when every host fails authorization (U20) — an expired token no longer spams a notification every 20 seconds; a manual Refresh retries and un-pauses
- Keyboard focus is visible on every button style (U34, WCAG 2.4.7); toolbar buttons are reachable by Tab (U35); initial focus lands on the tree; destructive menu items sit at the bottom after a separator (U17) and are red in every menu (A1 — per-menu inline styles are gone)
- Purge on VM delete is now opt-in (DELIGHT-5): the checkbox that also removes the guest from HA resources and backup jobs defaults to off
- Long VM names elide in the detail-panel title instead of pushing tabs and actions out of view (DELIGHT-1); duplicate VM names in the tree are disambiguated with the VMID (DELIGHT-8)
- The Add Server dialog validates the port (1–65535) where it is used (U24) and submits on Enter; the token section and the cluster field hide together with their labels and separator in PBS mode (U23)
- Task descriptions are no longer truncated at 30 characters (A9/DELIGHT-2) — the diagnostic text is the payload; a "running…" end time is a state, not an amber warning
- Icons rasterize at the screen device pixel ratio — sharp on HiDPI instead of stretched 1x bitmaps (U36)
- Toast copy-feedback recolors by re-rendering the style from tokens (A2); status colors in the PBS panel and card lists resolve at render time (A7/Д4) — no more stale light-theme hexes after a theme switch
- Closing the window while a VM action or a PBS request is still in flight no longer keeps live signal connections into the torn-down UI — a late worker reply could crash the process during garbage collection; in-flight workers are disconnected at teardown and their late replies become no-ops (the poll itself keeps running harmlessly)

**Performance**
- The tree loading skeleton is now the real structure built from configuration (U9) — no more jump from a flat stub list to the grouped tree the moment data arrives; the R11 profile (soft refresh, 200 VMs) stays within the ≤200 ms budget, so no incremental-tree machinery was needed (U1 not triggered)

**Internal**
- Shared form pattern for dialogs (Д8): one QFormLayout per dialog with spanning section headers (backup job, migrate VM dialogs)
- i18n mechanics: plural-aware trn(), retranslatable tr_list/tr_dict, QLocale formatters; translation version 52
- 7 new theme tokens documented in docs/THEMES.md; theme contract tests reworked (test_theme_engine.py, test_icon_language.py)
- Audit series UX-0..UX-8 (2026-10-16, 9 documents) + consolidated plan + execution report + release-delta audit (audit/2026-10-17); test suite 1736 → 1774
- CI hardening: an autouse fixture fails any test that leaves a QThreadPool worker running; the two leaks that made CI segfault during cyclic GC (an unattended GAP-6 flight polling 600 s and a real PBS request against a fake host) are fixed at the source; in-flight workers are disconnected at window teardown (see docs/archive/audits/AUDIT_2026-10-17_RELEASE_DELTA.md)

## v3.0.0 — Fleet Health, theme engine, command palette (production desktop)

**New features**
- Fleet Health (M4): cross-cluster health dashboard — backup compliance, version drift, storage runway and snapshot sprawl across all independent clusters ("the whole park at a glance"). Harness first (M4.0): `tests/harness/` with fake PVE/PBS APIs (in-memory cluster scenes), record/replay requests adapters with JSON fixtures (match on method+path+params), socket-free mounting into the real provider/proxmoxer path (fakes routed by host via a ProxmoxAPI patch in `provider._session`; `PbsClient` gained an optional `http` session DI seam). Matching engine as a pure domain module (`domain/backup_coverage.py`, M4.1) with pinned vzdump semantics — all > pool > vmid priority, exclude only with all, templates exempt, disabled jobs cover nobody, job intersections allowed, stateless recompute on fresh resources (VMs migrate between pools between runs) — table-driven tests. Report collection (`domain/fleet.py`, `fleet/collector.py`, M4.2) fans out per source with isolation: a failed source becomes an error entry and a "data from HH:MM" plate instead of an empty report; guest backup states come from vzdump task history (last ok/failed/attempt) plus an optional PBS snapshot mapping (verify-failed snapshots never count as successful). Version drift (`fleet/drift.py`) compares each node against the cluster leader (patch/minor/major/unknown — unparsable versions are shown, not hidden); storage runway (`fleet/runway.py`) fits least squares over a windowed rrddata series with gaps dropped, a 95% confidence interval on the slope and quality grades ok/sparse/no-trend/no-capacity/no-data. Snapshot sprawl scanner (`fleet/sprawl.py`) issues one request per VM through a bounded thread pool and aggregates forgotten snapshots (30-day threshold, age-less zombies count as forgotten, `current` excluded). Fleet Health dialog (`ui/fleet_health.py`, worker `backend/fleet.py`, M4.5) renders the "what's red where" report in four sections with severity colors (tokens only), double-click jumps to the object in the tree, clusters are collected in parallel (a thread per cluster), sprawl scan runs on demand from the dialog; launched from the toolbar, tray menu and Ctrl+Shift+F; strings translated in all 5 locales (i18n version 33)
- Performance foundation (M0): static sync-contract test (AST scanner — no sync client calls in UI), runtime contract guard on `PluginRegistry.create_provider` (caught and fixed a real DetailPanel timer bug), optimistic UI helper with tree spinners (pilot: VM power actions), perf baseline (`scripts/perf_session.py`, `docs/PERF_BASELINE.md`, CI smoke thresholds), PVE feature detection (`domain/compat.py`: `PveVersion`, `PVE_FEATURES`, `provider.supports()`)
- Theme engine (M1.1): 36 canonical color tokens, `Color` facade, theme plugin API v1, `load_theme()` pipeline (validation → facade → QSS + extra_qss → icons → persist), theme switcher in the status bar, built-in LightTheme
- KDE themes (M1.2): Breeze and Breeze Dark with exact KDE palettes (LGPL-2.0-or-later scheme files used as reference data), Oxygen, custom Graphite, and System theme that follows the OS color scheme live (colorSchemeChanged listener); theme plugins may override icons — Breeze/Breeze Dark ship an original filled fixed-color SVG set covering the entire icon registry (50 icons: all tree/toolbar/tab/action glyphs except the branded app mark), with density QSS; every icon renders at exactly the theme's base size — 24px under Breeze, tree/toolbar/toggle slots follow `icons.base_size()` (owner: "все иконки в 24px"; only the branded app mark stays 1.5×); monitoring charts repaint live on theme change (background, axes, title, series via token-tagged curves); every theme keeps WCAG text contrast (>=4.5 text/status, >=3.0 dim/disabled; dark themes use dark selection text on accent) — status/danger/disabled tokens deviate from scheme values where legibility required it, locked by a contrast test; text widgets (QLabel/QCheckBox/QRadioButton/QGroupBox) are background-transparent so labels on cards match the card surface, not the window background; MetricCard re-styles its inline colors on theme change (weakref card registry, token-tagged value colors) and sizes by content — fixed 84px height clipped 18pt values
- App branding (designer kit, 2026-09-15): original V+D monogram replaces the programmatic mark — vector SVG assets in `virtdeck/ui/brand_assets/` (light/dark app tiles, toolbar lockup with fixed designer colors, mono marks, 16 tray state icons: ok/error/offline per theme, light/dark and compact); tray icon now reflects connection state (offline/error/ok); installer icons shipped — hicolor PNGs for deb/rpm, `.ico` for NSI, PyInstaller window icon
- Command palette (M2, first wave): declarative action registry (`ui/action_registry.py`, Qt-free core — `Selection` descriptor, `ActionSpec`, fuzzy search with prefix/word/substring/subsequence ranking); Ctrl+K palette (`ui/command_palette.py`) filtered by the current tree selection with a context header, live fuzzy search, keyboard navigation (arrows/Enter/Esc, click to run), shortcuts shown right-aligned, dangerous actions in danger color; frameless popup closes on outside click, restyles on theme change; registry seeds app actions — toolbar globals (add server, refresh, global search, export/import config, about, quit) plus delete and VM/CT power actions (start/shutdown/reboot/stop/reset/resume/console) reusing the exact handlers of the tree context menu with enabled-predicates by VM status/template; `TreePanel.current_selection()` builds the selection descriptor (vm/ct/template/host/storage/cluster/pool/pbs/group); palette strings translated in all 5 locales (i18n version 32). Second wave: multi-selection shows bulk VM actions ("Start all"…) instead of singles via `Selection.vm_keys`; the tree context menu's VM block (bulk + power actions + console) is now built from the same ActionSpec registry (`register_vm_actions` — one source of labels/icons/enabled for menu and palette, disabled items shown per menu semantics); fixed two stale tests hardcoding the pre-audit light DANGER hex. Third wave: the whole tree context menu is registry-driven — VM tools (noVNC console, Migrate, Clone, Convert to VM/Template, Add/Remove from HA, Delete VM) and the host/cluster/group/storage blocks all come from ActionSpec (menu keeps structural presence rules: tree mode, template availability, storage api-host resolution via new TreePanel helpers; Trust SSL with its dynamic label and Edit note… stay menu-side on purpose); the palette now offers context actions for every object type (host/cluster/group/storage selections included)

**Changed**
- Server tree redesigned to a single column without a header (2026-10-08 pass, user request): secondary info — host/cluster/storage/group notes (FQDN by default) and datastore/storage usage — is rendered by a two-line item delegate as a pale smaller line under the name (INFO_ROLE) instead of the second "Info" column; the [running/total] VM counters stay as a name suffix (user's explicit call); tooltips merge node metrics with the note; column drag/resize and its persisted header state are removed (stale ui_state keys are ignored); rows are compacted — QSS item padding 3px→1px vertical with min-height 20px (including the Breeze density QSS that previously re-thickened rows and shadowed the base value under Breeze/System themes) and the info line tucked into the row padding (two-line row ~41px, single-line ~26px — the 24px icon is the floor). The toolbar brand lockup scales with the theme base icon size (24px → 42px high, ×1.75 per user's call, was fixed 22px)
- Icons unified at a 24px base size across all themes (previously 16px in Light/Oxygen/Graphite/System, 24px only under Breeze): `icons.ICON_SIZE` and the theme-engine fallback default to 24, every built-in theme plugin declares `icon_size = 24` (System resolves through Breeze), the branded app mark keeps its 1.5× relative scale. Widgets without an explicit `setIconSize` (detail-panel tabs, buttons, item-view tables — anything relying on the Qt default) now follow the theme base size too, via an application-wide `QProxyStyle` overriding the icon pixel metrics (`PM_SmallIconSize`, `PM_ListViewIconSize`, `PM_IconViewIconSize`, `PM_TabBarIconSize`) — previously they fell back to the Qt default 16px even after the unification. Fleet Health polish: report sections render expanded by default (Qt kept freshly built items collapsed, hiding all rows behind section headers), child rows no longer repeat the cluster name in the first column, the "data from HH:MM" plate turns warning-colored on partial data, section headers are bold and dim, dialog buttons carry refresh/snapshot icons, the snapshot scan reports aggregated progress ("Scanning… 45/120") and the cluster icon distinguishes a fully failed collection (error) from usable partial data (warning)

**Bug fixes**
- Theme re-application guard (2026-10-08 freeze report): picking the already-active theme in the status-bar combo no longer re-runs the full `load_theme` pipeline — a redundant `setStyleSheet` re-polishes every widget in the app and froze the main thread for seconds on a large session; retry after a failed switch stays possible. The hot `pixelMetric` path of the icon proxy style was also slimmed (module-level metric tuple, cached `base_size` — no per-call imports; measured: the Python override itself is ~0.1s of the whole re-polish, the rest is Qt's own QSS work)
- Add Server dialog (2026-10-08 user report): the three-section body is wrapped in a scroll area and the dialog minimum height lowered to 480px — on scaled screens the old 660px minimum compressed the layout below its minimum size and widgets overlapped
- Cluster page (2026-10-08 user report): the quorum table now fits its content height via `fit_table_height` (it kept its ~256px+ sizeHint regardless of row count — two nodes produced half a page of dead space that squeezed the host list below) and the redundant "Online" column is dropped — node online status is already shown in the host list right under the table
- Theme switching (2026-09-15): toolbar and detail-panel action/tab icons are now reassigned on theme change (they kept stale light-theme QIcon references and stayed dark-on-dark in dark themes); plain QWidget containers get the theme background in QSS — the central placeholder and the tasks header no longer glow with the system light palette in dark themes; `init_icons()` now consults theme icon overrides for every name (previously only 7 of 51 were applied to the cache — e.g. the Breeze search icon was silently ignored); a startup crash with a real system tray is fixed (`_soft_had_errors` was read by `_update_tray_state()` before initialization — offscreen test environments never hit the tray path)
- First-run fixes (zero-start pass): the pre-3.0 config directory (`~/.config/pve-center` etc.) is renamed to `virtdeck` on first start so hosts/UI state survive the rename; Add Server dialog defaults to port 8006 for PVE (was 8007), auto-swaps 8006↔8007 on type change (custom ports kept) and the port field stays visible for both types; the token Show button sizes to its label (was clipped in ru locale); clusters are now detected automatically via `/cluster/status` after token creation (cluster name auto-filled, `cluster_rep` set without the manual checkbox, which was removed)

**Breaking / rename**
- PVECenter renamed to **VirtDeck**: Python module `pve_center` → `virtdeck`, console script, deb/rpm/NSI package names, GitHub repo (`mcluremail/virtdeck`), config directory (`~/.config/pve-center` → `~/.config/virtdeck`), keyring service (`pvecenter` → `virtdeck`); tokens stored under the legacy keyring service are migrated transparently on first read
- PVE API tokens created on servers by new host additions are named `virtdeck-*` (previously `pvecenter-*`); tokens of existing hosts keep working unchanged

**Internal**
- UI audit (full pass, `docs/archive/audits/AUDIT_2026-10-08.md`): locale-fit harness `tests/ui/test_locale_fit.py` (16 dialogs + cluster tasks widget × 6 locales, sizeHint vs maximum constraints, DB seeding isolated); 60 text buttons converted from fixed to minimum width (fr/ru clips), delete-VM and confirm dialogs un-fixed with word wrap, storage dialog wrapped in a scroll area, tasks filter bar and PBS/role spacing polished, card-list fixed columns gained full-value tooltips
- Incremental audit per `docs/AUDIT_PROCESS.md` (`docs/archive/audits/AUDIT_2026-10-06.md`, tag `audit/2026-10-06`): delta v2.13.0 → M2 (23 commits) — theme engine, rename migrations, brand, first-run, M0/M1/M2; fixed palette offering host actions on the initial-load skeleton placeholder with an empty host name (E1) and a stale palette icon size after theme switch (E2); 5 observations recorded
- 1129 tests (M0 contracts, optimistic UI, perf smoke, compat matrix, theme plugins incl. full Breeze icon registry coverage + exact-24px sizing + live chart retheme, brand assets/tray states incl. tray-available startup, add-server dialog, keyring and config-dir legacy migration; M2 action registry + command palette incl. menu parity and bulk-selection; M4 test harness — fake PVE/PBS scenes + record/replay, backup compliance matching engine, fleet collector with partial failure, drift/runway/sprawl analytics, Fleet Health dialog with cluster grouping by tree semantics incl. the static sync-contract guard), ruff clean

## v3.0.1 – v3.0.7 (index)

Full notes: [`docs/archive/legacy/CHANGELOG.full.md`](docs/archive/legacy/CHANGELOG.full.md).

| Version | Title |
|---|---|
| v3.0.7 | honest task outcomes and visible degradation (external audit stage 6.3.4) |
| v3.0.6 | data honesty and transport error classification (external audit stages 6.2.3, 6.3 and 6.3.1) |
| v3.0.5 | backup job safety and Fleet Health honesty (external audit stages 6.1.1 and 6.2.1) |
| v3.0.4 | connection identity and safe cache restore (external audit stage 5.1) |
| v3.0.3 | data integrity and concurrent refresh (external audit stages 4 and 4.2) |
| v3.0.2 | provider/API layer fixes (external audit stage 3.1) |
| v3.0.1 | honest VM/CT operations (external audit stage 2) |

## Older releases (v2.x)

Full notes: [`docs/archive/legacy/CHANGELOG.full.md`](docs/archive/legacy/CHANGELOG.full.md).

| Version | Title |
|---|---|
| v2.13.0 | cluster create/join via UI, storage management, stabilization (last 2.x) |
| v2.12.0 | Proxmox Backup Server integration, built-in noVNC console, backend package |
| v2.11.3 | performance: fast startup, no freeze on first selection |
| v2.11.2 | spinners, stale-tree fix, faster startup/shutdown |
| v2.11.1 | hotfix: crash on cluster summary quorum card |
| v2.11.0 | tree redesign: flat tree, Hosts/Storages view modes |
| v2.10.0 | tree notes, global search, snapshot rollback, bulk actions, host groups |
| v2.9.0 | VM templates, cloning, audit fixes, update check |
| v2.8.1 | audit bug fixes |
| v2.8.0 | vzdump backup & restore, backup jobs, cluster tabs |
| v2.7.0 | hardware management, storage operations, audit |
| v2.6.0 | features & fixes |
| v2.5.1 | bugfix release |
| v2.5.0 | UI redesign |
