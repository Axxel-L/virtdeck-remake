#!/usr/bin/env python3
"""Regenerate packaging/virtdeck.icns from the brand SVG (macOS only).

Requires PySide6 for rasterization and the Xcode command line tools
(sips, iconutil). The committed .icns is the normal build input; this
script exists so a brand change can be reproduced.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SVG = ROOT / "virtdeck" / "ui" / "brand_assets" / "icon-light.svg"
OUT = ROOT / "packaging" / "virtdeck.icns"

SIZES = (16, 32, 128, 256, 512)


def render_1024(dest: Path) -> None:
    from PySide6.QtCore import QByteArray, Qt
    from PySide6.QtGui import QGuiApplication, QImage, QPainter
    from PySide6.QtSvg import QSvgRenderer

    app = QGuiApplication.instance() or QGuiApplication([])  # noqa: F841
    renderer = QSvgRenderer(QByteArray(SVG.read_bytes()))
    image = QImage(1024, 1024, QImage.Format_ARGB32)
    image.fill(Qt.transparent)
    painter = QPainter(image)
    renderer.render(painter)
    painter.end()
    image.save(str(dest))


def main() -> int:
    if sys.platform != "darwin":
        print("make_macos_icon.py only runs on macOS", file=sys.stderr)
        return 1
    for tool in ("sips", "iconutil"):
        if shutil.which(tool) is None:
            print(f"missing {tool}", file=sys.stderr)
            return 1

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        master = tmp_path / "master.png"
        iconset = tmp_path / "virtdeck.iconset"
        iconset.mkdir()
        render_1024(master)
        for size in SIZES:
            subprocess.run(
                ["sips", "-z", str(size), str(size), str(master),
                 "--out", str(iconset / f"icon_{size}x{size}.png")],
                check=True, stdout=subprocess.DEVNULL,
            )
            double = size * 2
            subprocess.run(
                ["sips", "-z", str(double), str(double), str(master),
                 "--out", str(iconset / f"icon_{size}x{size}@2x.png")],
                check=True, stdout=subprocess.DEVNULL,
            )
        OUT.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(OUT)],
                       check=True)
    print(f"OK: {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
