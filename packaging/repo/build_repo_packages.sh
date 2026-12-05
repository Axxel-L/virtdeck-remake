#!/usr/bin/env bash
# Manual, out-of-band package-repository builder.
#
# This replaces the old .github/workflows/repo-packages.yml, which pointed at
# the original maintainer's private repository. It is NOT part of CI. Run it
# locally (or on your own infrastructure) when you host packages that distro
# archives do not ship:
#   - python3-pyside6   (PySide6 from the official wheel, per Debian/Ubuntu)
#   - python3-proxmoxer (from the PyPI sdist, per Fedora release)
#
# Usage:
#   packaging/repo/build_repo_packages.sh [OUTPUT_DIR]
#
# Requirements: docker (or podman), network access to PyPI. Artifacts land in
# OUTPUT_DIR (default: packaging/repo/dist). Publishing/uploading is left to
# the operator; this script never talks to a private host.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
OUT="${1:-$ROOT/packaging/repo/dist}"
mkdir -p "$OUT"

RUNTIME="${CONTAINER_RUNTIME:-docker}"
command -v "$RUNTIME" >/dev/null 2>&1 || {
  echo "error: $RUNTIME not found (set CONTAINER_RUNTIME)" >&2
  exit 1
}

PYSIDE_VERSION="${PYSIDE_VERSION:-6.11.2}"
PROXMOXER_VERSION="${PROXMOXER_VERSION:-}"

build_pyside_deb() {
  local image="$1" suite="$2" glib="$3" alsa="$4"
  echo "==> python3-pyside6 $PYSIDE_VERSION ($suite / $image)"
  "$RUNTIME" run --rm -v "$OUT:/out" -e PYSIDE="$PYSIDE_VERSION" \
    -e GLIB="$glib" -e ALSA="$alsa" "$image" bash -lc '
      set -e
      apt-get update -qq
      DEBIAN_FRONTEND=noninteractive apt-get install -y -qq python3-pip
      PYVER=$(python3 -c "import sys; print(f\"{sys.version_info[0]}.{sys.version_info[1]}\")")
      PYNEXT=$(python3 -c "import sys; print(f\"{sys.version_info[0]}.{sys.version_info[1]+1}\")")
      ABLABEL="py$(printf %s "$PYVER" | tr -d .)"
      SITE=/tmp/stage/usr/lib/python3/dist-packages
      mkdir -p /tmp/stage/DEBIAN "$SITE"
      pip3 install --no-compile --break-system-packages --target "$SITE" "PySide6==${PYSIDE}"
      SIZE=$(du -sk /tmp/stage | cut -f1)
      cat > /tmp/stage/DEBIAN/control <<EOF
Package: python3-pyside6
Version: ${PYSIDE}-4+${ABLABEL}
Section: python
Priority: optional
Architecture: amd64
Installed-Size: ${SIZE}
Depends: python3 (>= ${PYVER}), python3 (<< ${PYNEXT}), libgl1, libegl1, libxkbcommon0, libdbus-1-3, libx11-6, libxcb1, libxext6, libxfixes3, libxrandr2, libxrender1, libxtst6, libdrm2, libgbm1, libatomic1, libfontconfig1, ${GLIB}, ${ALSA}, libnss3
Provides: libpyside6-py3 (= ${PYSIDE}), libshiboken6-py3 (= ${PYSIDE})
Conflicts: libpyside6-py3, libshiboken6-py3
Replaces: libpyside6-py3, libshiboken6-py3
Maintainer: VirtDeck Remake
Description: Qt 6 bindings for Python 3 (PySide6, from the official wheel)
 Full PySide6 converted from the official manylinux wheel.
EOF
      dpkg-deb --build --root-owner-group /tmp/stage \
        "/out/python3-pyside6_${PYSIDE}-4+${ABLABEL}_${suite}_amd64.deb"
    '
}

build_proxmoxer_rpm() {
  local fc="$1"
  echo "==> python3-proxmoxer (fedora/$fc)"
  "$RUNTIME" run --rm -v "$OUT:/out" -e PROXMOXER="$PROXMOXER_VERSION" \
    "fedora:$fc" bash -lc '
      set -e
      dnf install -y -q python3-pip python3-devel python3-setuptools rpm-build curl
      if [ -z "${PROXMOXER}" ]; then
        PROXMOXER=$(curl -fsSL https://pypi.org/pypi/proxmoxer/json \
          | python3 -c "import json,sys; print(json.load(sys.stdin)[\"info\"][\"version\"])")
      fi
      mkdir -p /tmp/rpmbuild/{BUILD,RPMS,SOURCES,SPECS}
      curl -fsSL -o /tmp/rpmbuild/SOURCES/proxmoxer-${PROXMOXER}.tar.gz \
        "https://files.pythonhosted.org/packages/source/p/proxmoxer/proxmoxer-${PROXMOXER}.tar.gz"
      cat > /tmp/rpmbuild/SPECS/proxmoxer.spec <<EOF
Name:           python3-proxmoxer
Version:        ${PROXMOXER}
Release:        1%{?dist}
Summary:        Python wrapper for the Proxmox API
License:        MIT
URL:            https://github.com/proxmoxer/proxmoxer
Source0:        proxmoxer-%{version}.tar.gz
BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  python3-setuptools
%description
Proxmoxer is a wrapper around the Proxmox REST API.
%prep
%autosetup -n proxmoxer-%{version}
%build
%py3_build
%install
%py3_install
%files
%{python3_sitelib}/proxmoxer/
%{python3_sitelib}/proxmoxer-*/
EOF
      rpmbuild -bb --define "_topdir /tmp/rpmbuild" \
        /tmp/rpmbuild/SPECS/proxmoxer.spec
      cp /tmp/rpmbuild/RPMS/noarch/*.rpm /out/
    '
}

# suite / image / libglib / libasound
build_pyside_deb debian:bookworm bookworm libglib2.0-0 libasound2
build_pyside_deb ubuntu:24.04  noble    libglib2.0-0t64 libasound2t64
build_pyside_deb debian:trixie trixie   libglib2.0-0t64 libasound2
build_pyside_deb ubuntu:26.04  resolute libglib2.0-0t64 libasound2

build_proxmoxer_rpm 43
build_proxmoxer_rpm 44

echo "OK: $OUT"
