# Building VirtDeck for macOS

VirtDeck is a PySide6 desktop app. On macOS it is packaged as a single
`VirtDeck.app` bundle with PyInstaller. Apple Silicon (`arm64`) is the
primary target; an Intel Mac can build the same spec natively.

## Prerequisites

- macOS 12+ (the bundle declares `LSMinimumSystemVersion` 11.0).
- Python 3.10–3.13 through `uv` (managed interpreter is fine).
- Xcode Command Line Tools for icons and optional signing:
  `xcode-select --install`.

## Build

```bash
uv sync --extra dev --extra packaging
scripts/build_macos.sh
```

The script runs:

```bash
pyinstaller packaging/virtdeck-macos.spec --noconfirm
```

Artifact: `dist/VirtDeck.app`. Launch it from Finder or:

```bash
open dist/VirtDeck.app
```

## Headless smoke check

CI uses the same command before building the bundle:

```bash
QT_QPA_PLATFORM=offscreen .venv/bin/python -m virtdeck --smoke
```

`--smoke` creates a `QApplication` on the offscreen platform, builds the
whole `MainWindow`, and exits 0. The window is constructed with
`smoke=True`, which skips the initial refresh, the auto-refresh/tasks
timers, the update check and the freeze detector, so no socket is opened.

## App icon

`packaging/virtdeck.icns` is generated from
`virtdeck/ui/brand_assets/icon-light.svg`. To regenerate after a brand
change on macOS:

```bash
.venv/bin/python scripts/make_macos_icon.py
```

HeroIcons has no brand mark, so the app/tray logo remains the VirtDeck
monogram (documented exception in `docs/THIRD-PARTY-NOTICES.md`).

## Configuration and credentials

- Config/UI state: `~/Library/Application Support/virtdeck` (the default
  platform path in `virtdeck/config.py`). Setting `XDG_CONFIG_HOME`
  explicitly overrides it for tests and portable installs.
- API tokens: the macOS Keychain through `keyring` (service `virtdeck`,
  key `node:<name>`).

Nothing is written outside those locations.

## Signing and notarization (optional)

Credentials are **never** stored in the repository. Pass them through the
environment:

```bash
export MACOS_SIGN_IDENTITY="Developer ID Application: Your Name (TEAMID)"
export APPLE_ID="you@example.com"
export APPLE_TEAM_ID="TEAMID"
export APPLE_APP_PASSWORD="app-specific-password"
scripts/build_macos.sh
```

The script signs with `codesign --options runtime`, submits the zipped app
with `xcrun notarytool submit --wait`, and staples the ticket. Without
these variables the build is unsigned but still launchable locally.

GitHub Actions: the `macos` release job uploads `VirtDeck.app` (zipped) as
an artifact. Add the variables as repository secrets to enable signing and
notarization; the job stays functional without them.

## CI

`ci.yml` has a `macos-smoke` job on `macos-14`:

```bash
uv sync --extra dev
QT_QPA_PLATFORM=offscreen .venv/bin/python -m virtdeck --smoke
```

The release workflow builds and uploads the `.app` next to the Linux and
Windows artifacts.

## Troubleshooting

- `qt.qpa.plugin: could not find the Qt platform plugin` when running
  headless: set `QT_QPA_PLATFORM=offscreen`.
- Gatekeeper blocks an unsigned build: right-click → Open, or sign and
  notarize as above.
- `iconutil: command not found`: install the Xcode Command Line Tools.
- Missing icons after a manual bundle: confirm
  `dist/VirtDeck.app/Contents/Frameworks/virtdeck/ui/icons/heroicons`
  exists; the spec vendors the manifest plus all three variants.
