# VirtDeck Remake

<p align="center">
  <img src="docs/assets/virtdeck-banner.svg" alt="VirtDeck stacked deck brand" width="1280">
</p>

[![License](https://img.shields.io/badge/license-GPL--3.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![UI](https://img.shields.io/badge/UI-PySide6-green.svg)](https://doc.qt.io/qtforpython/)
[![Platform](https://img.shields.io/badge/platform-macOS%20%7C%20Windows%20%7C%20Linux-lightgrey.svg)](#)

**Version 0.1.0-dev** · Desktop client for **Proxmox VE** (8006) and
**Proxmox Backup Server** (8007).

> **Attribution.** This repository is a personal remake/derivative of
> **[mcluremail/virtdeck](https://github.com/mcluremail/virtdeck)**. All credit
> for the original work belongs to its author. It keeps the original
> GPL-3.0 license and third-party notices.

## What it does

- Multi-cluster monitoring in one window: hosts, VMs/CTs, storages, tasks.
- VM/CT lifecycle: start, stop, shutdown, reboot, reset, snapshots, clone,
  migrate, bulk power actions with optimistic UI.
- PBS read-only: datastores, snapshots, jobs.
- Fleet Health: backup compliance, version drift, storage runway, snapshot
  sprawl.
- Theme-aware HeroIcons, five UI languages (ru, ar, zh, fr, es).

The layers are **UI → backend workers → DataProvider → PVE/PBS**. Swapping a
data source is the point: `virtdeck/provider/_provider.py` defines the seam,
`virtdeck/plugins.create_provider(cfg)` dispatches on `cfg["type"]`.

## Run from source

```bash
uv sync --extra dev
.venv/bin/python -m virtdeck
```

Headless smoke check (no network, offscreen Qt):

```bash
QT_QPA_PLATFORM=offscreen .venv/bin/python -m virtdeck --smoke
```

## Builds

| Platform | Command | Artifact |
|---|---|---|
| macOS | `scripts/build_macos.sh` | `dist/VirtDeck.app` |
| Windows | `pyinstaller packaging/virtdeck-win.spec` | `dist/virtdeck/` |
| Linux | `pyinstaller packaging/virtdeck-linux.spec` | `dist/virtdeck/` |
| Python | `uv build` | wheel + sdist |

macOS details, signing and notarization: [`docs/BUILD_MACOS.md`](docs/BUILD_MACOS.md).
Rebuild plan and decisions: [`docs/REBUILD_PLAN.md`](docs/REBUILD_PLAN.md).

## Quality gates

```bash
.venv/bin/ruff check virtdeck tests tools
QT_QPA_PLATFORM=offscreen .venv/bin/python -m pytest -q
python3 scripts/check_release.py
```

CI runs lint, tests on Python 3.10 and 3.13, a macOS smoke build, and release
checks. Total workflow size stays under 250 lines.

## License

GPL-3.0-only. See [`LICENSE`](LICENSE). Bundled HeroIcons are MIT; noVNC is
MPL-2.0; see [`docs/THIRD-PARTY-NOTICES.md`](docs/THIRD-PARTY-NOTICES.md).
VirtDeck is not affiliated with Proxmox Server Solutions GmbH or KDE e.V.
