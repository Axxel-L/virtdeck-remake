#!/usr/bin/env bash
# Build dist/VirtDeck.app on macOS (Apple Silicon by default).
#
#   uv sync --extra dev --extra packaging
#   scripts/build_macos.sh
#
# Optional (secret-gated, never hardcoded):
#   MACOS_SIGN_IDENTITY   "Developer ID Application: ..."
#   APPLE_ID, APPLE_TEAM_ID, APPLE_APP_PASSWORD   notarization (notarytool)
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PYTHON="${PYTHON:-$ROOT/.venv/bin/python}"
if [ ! -x "$PYTHON" ]; then
  echo "error: $PYTHON not found; run 'uv sync --extra dev --extra packaging'" >&2
  exit 1
fi
if ! "$PYTHON" -c 'import PyInstaller' >/dev/null 2>&1; then
  echo "error: PyInstaller missing; run 'uv sync --extra dev --extra packaging'" >&2
  exit 1
fi

# Keep the committed .icns in sync with the brand asset when possible.
if [ ! -f packaging/virtdeck.icns ] && command -v iconutil >/dev/null 2>&1; then
  "$PYTHON" scripts/make_macos_icon.py
fi

"$PYTHON" -m PyInstaller packaging/virtdeck-macos.spec --noconfirm

APP="dist/VirtDeck.app"
if [ ! -d "$APP" ]; then
  echo "error: PyInstaller did not produce $APP" >&2
  exit 1
fi

if [ -n "${MACOS_SIGN_IDENTITY:-}" ]; then
  echo "Signing with $MACOS_SIGN_IDENTITY"
  xattr -cr "$APP"
  codesign --deep --force --options runtime --timestamp \
    --sign "$MACOS_SIGN_IDENTITY" "$APP"
  codesign --verify --deep --strict --verbose=2 "$APP"
fi

if [ -n "${APPLE_ID:-}" ] && [ -n "${APPLE_TEAM_ID:-}" ] \
   && [ -n "${APPLE_APP_PASSWORD:-}" ]; then
  echo "Submitting for notarization"
  ditto -c -k --keepParent "$APP" dist/VirtDeck-notarize.zip
  xcrun notarytool submit dist/VirtDeck-notarize.zip \
    --apple-id "$APPLE_ID" \
    --team-id "$APPLE_TEAM_ID" \
    --password "$APPLE_APP_PASSWORD" \
    --wait
  xcrun stapler staple "$APP"
  rm -f dist/VirtDeck-notarize.zip
fi

echo "OK: $APP"
