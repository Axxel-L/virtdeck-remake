#!/usr/bin/env python3
"""Regenerate the Windows icon from the same light app tile SVG."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QByteArray, QRectF, Qt
from PySide6.QtGui import QImage, QPainter
from PySide6.QtSvg import QSvgRenderer

ROOT = Path(__file__).resolve().parent.parent
SVG = ROOT / "virtdeck" / "ui" / "brand_assets" / "icon-light.svg"
OUT = ROOT / "packaging" / "virtdeck.ico"


def main() -> int:
    renderer = QSvgRenderer(QByteArray(SVG.read_bytes()))
    image = QImage(256, 256, QImage.Format_ARGB32)
    image.fill(Qt.transparent)
    painter = QPainter(image)
    renderer.render(painter, QRectF(0, 0, 256, 256))
    painter.end()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    if not image.save(str(OUT), "ICO"):
        raise SystemExit(f"could not write {OUT}")
    print(f"OK: {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
