# Release process

A release is a tagged commit that produces four artifact sets: Python
wheel/sdist, Linux bundle, Windows bundle and macOS `.app`. The process is
deliberately small; the previous upstream package-repository pipeline is gone.

## Versioning

Semantic versioning. The rebuild is on the `0.1.x` line:

| Change | Pattern |
|---|---|
| Fix | `0.1.X` |
| Feature | `0.X.0` |
| Global change | `X.0.0` |

Pre-releases use the `-dev` suffix (`0.1.0-dev`, normalized to
`0.1.0.dev0` by build tools). Tags keep the human form: `v0.1.0-dev`.

Branches: feature work lands on `dev`; `main` is the stable line. CI must
cover both branches. Tag a release only from `main` after merging `dev`.

The version lives in two code files and the lock:

1. `pyproject.toml` (`[project] version`)
2. `virtdeck/__init__.py` (`__version__`)
3. `uv lock` (regenerates the `virtdeck` package entry)

They must agree; `python3 scripts/check_release.py` enforces the first two and
CI installs from the lock.

Tag names may use `v0.1.0-dev` while project metadata uses `0.1.0.dev0`.
The release workflow normalizes both forms and fails before building if the
tag does not match `pyproject.toml` and `virtdeck/__init__.py`.

## Steps

1. **Changelog** — add a `## vX.Y.Z` section at the top of `CHANGELOG.md`
   (English, New features / Bug fixes / Internal).
2. **Version bump** — `pyproject.toml`, `virtdeck/__init__.py`, then
   `uv lock`.
3. **README** — update the `**Version X.Y.Z**` marker and any platform or
   build claim that changed.
4. **Docs** — `docs/REBUILD_PLAN.md` status table if scope moved;
   `docs/THIRD-PARTY-NOTICES.md` if a dependency changed.
5. **Gates**:
   ```bash
   .venv/bin/ruff check virtdeck tests tools
   QT_QPA_PLATFORM=offscreen .venv/bin/python -m pytest -q
   QT_QPA_PLATFORM=offscreen .venv/bin/python -m virtdeck --smoke
   python3 scripts/check_release.py
   ```
6. **Commit** `release: vX.Y.Z — <summary>` (only when the user asks).
7. **Tag** the release commit: `git tag vX.Y.Z && git push origin vX.Y.Z`.

## What the tag produces

`.github/workflows/release.yml` runs on `v*` tags and `workflow_dispatch`:

| Job | Artifact |
|---|---|
| `dist` | `virtdeck-X.Y.Z-py3-none-any.whl`, sdist (`uv build`, `twine check`) |
| `linux` | `virtdeck-linux.tar.gz` (PyInstaller onedir) |
| `windows` | `virtdeck-windows.zip` (PyInstaller onedir) |
| `macos` | `VirtDeck-macos.zip` (PyInstaller `.app`) |
| `release` | all artifacts + `checksums.txt` on the GitHub Release |

`workflow_dispatch` builds the same artifacts without creating a release.
Tags create a GitHub Release and tags containing `-` are prereleases.

## macOS signing and notarization

Optional and secret-gated (`docs/BUILD_MACOS.md`). Add these repository
secrets; the job still works without them (unsigned local-launchable build):

- `MACOS_SIGN_IDENTITY` — `Developer ID Application: ...`
- `MACOS_CERTIFICATE_P12` — base64-encoded Developer ID `.p12`
- `MACOS_CERTIFICATE_PASSWORD` — password for the `.p12`
- `APPLE_ID`
- `APPLE_TEAM_ID`
- `APPLE_APP_PASSWORD` — app-specific password

Never hardcode credentials or commit certificates.

## After the release

1. Download the macOS zip on an Apple Silicon Mac, extract and launch
   `VirtDeck.app`.
2. Verify `checksums.txt` against the downloaded files.
3. Update the release body with the `CHANGELOG.md` section; the workflow
   template is intentionally generic.
4. Do not recreate release assets by hand: rerun `workflow_dispatch` and
   re-upload, so all platforms come from one commit.

## Package-repository packages (manual, not CI)

If you host `python3-pyside6` / `python3-proxmoxer` packages, build them
out-of-band with `packaging/repo/build_repo_packages.sh`. The script only
writes local artifacts; publishing is the operator's responsibility.
