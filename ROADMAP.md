# ROADMAP.md

> Token-light roadmap. The full per-milestone detail and shipped history live in
> [`docs/archive/legacy/ROADMAP.full.md`](docs/archive/legacy/ROADMAP.full.md);
> this file keeps the current state and the forward plan.

## Current state (v3.1.x)

- v3.1.x — UX/UI consolidation shipped (v3.1.0).
- v3.5 "Platform" — in progress: domain models, DataProvider seam and the plugin
  seed already exist (see `virtdeck/domain/`, `virtdeck/provider/`, `virtdeck/plugins/`).
- New Fleet Health features are scheduled for 3.x.x, not a new major.

## PVE version support

| Line | Status | Notes |
|---|---|---|
| PVE 7.x | ✅ | jobs via `/cluster/backup`; 7.0 lacks `schedule`/`download-url` |
| PVE 8.x | ✅ | full coverage |
| PVE 9.x | ✅ | VNC password+TLS, `schedule` replaces `starttime`/`dow`, HA groups deprecated |

## Shipped (summary)

- **v3.1.0** — UX/UI consolidation: theme engine v2, brand icon layer, live tree filter.
- **v3.0.0** — Fleet Health, theme engine, command palette (production desktop).
- **v2.13.0** — cluster create/join via UI, storage CRUD, metrics history.
- **v2.12.0** — Proxmox Backup Server integration, built-in noVNC console.
- **v2.10.0** — flat tree, tree notes, global search, snapshot rollback, bulk actions, groups.

Per-milestone details: [`docs/archive/legacy/ROADMAP.full.md`](docs/archive/legacy/ROADMAP.full.md).

## v3.5 — Platform

- ✅ Domain models (UI migrated off raw dicts in v2.10).
- ✅ DataProvider `Protocol` + `ProxmoxProvider` facade (`provider/_provider.py`).
- ✅ Plugin API seed: `ProviderPlugin`, `PluginRegistry`, `create_provider(cfg)`.
- Known tech debt (deliberately still dict-based): backups/vzdump until B17;
  `rrddata` samples; `VmDetailWorker` config; `cfg` dictionaries (by design).

## Fleet Health backlog (3.x.x)

- Thresholds in Settings; green per-section summary; CSV export.
- SQLite report history + week-over-week diff.
- Runway 2.0: Theil–Sen, daily maxima, worst-case week window.
- Cluster fallback endpoints; bounded parallel rrddata/sprawl.
- Reference coverage via `GET /cluster/backup-info/not-backed-up` (PVE 8+).
- Exclusions with reason / `nobackup` tag; offsite checks; freshness vs job schedule.
- New sections: PBS health, quorum/HA, PVE EOL table, memory N+1, ZFS/SMART.
- Hypothesis tests for the coverage engine.

## v4.0 — Optional server side

Inventory, centralized cache, history, event bus, REST/WebSocket. Keep the
DataProvider Protocol open to push events (WebSocket subscription) without
rewriting the UI; do not pre-emptively rewrite the synchronous facade.

## v4.5

Audit, notifications, CLI.

## v5.0 — Policy engine and automation

Recommendations, affinity/anti-affinity, load balancing, maintenance policies,
DRS-like capabilities, predictive analytics.

## Explicitly not in 3.0

Mobile client, server side (v4.0), IaC/Terraform, duplicating Pulse,
Telegram/Email/Matrix notifications, firewall management, update management,
DRS/load balancing.
