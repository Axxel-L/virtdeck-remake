#!/usr/bin/env python3
"""Render a contact sheet of every semantic HeroIcon (light + dark, 24/48 px).

Usage:
    .venv/bin/python scripts/icon_pack_preview.py [out.png]

Default output: ~/virtdeck-icon-preview.png. Offscreen only; no network.
"""
from __future__ import annotations

import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QRect, Qt
from PySide6.QtGui import QColor, QGuiApplication, QImage, QPainter

from virtdeck.plugins._themes import GraphiteTheme
from virtdeck.ui import icons, theme

OUT = sys.argv[1] if len(sys.argv) > 1 else \
    os.path.expanduser("~/virtdeck-icon-preview.png")

MARGIN = 24
LABEL_W = 260
CELL = 64
ROW_H = 54
TITLE_H = 44
COLHEAD_H = 24
GAP = 18


def _rows():
    return [name.value for name in icons.IconName]


def _height():
    return TITLE_H + COLHEAD_H + ROW_H * len(_rows())


def _draw_strip(p, rect, *, color, bg, text, text_sec, title):
    p.fillRect(rect, QColor(bg))
    y = rect.top()

    f = p.font()
    f.setBold(True)
    p.setFont(f)
    p.setPen(QColor(text))
    p.drawText(rect.left() + MARGIN, y, rect.width() - 2 * MARGIN, TITLE_H,
               Qt.AlignVCenter, title)
    y += TITLE_H

    f.setBold(False)
    p.setFont(f)
    x0 = rect.left() + MARGIN + LABEL_W
    p.setPen(QColor(text_sec))
    for i, head in enumerate(["outline 24", "solid 24", "mini 20", "outline 48"]):
        p.drawText(x0 + i * CELL, y, CELL, COLHEAD_H, Qt.AlignCenter, head)
    y += COLHEAD_H

    for name in _rows():
        cy = y + ROW_H // 2
        p.setPen(QColor(text))
        p.drawText(rect.left() + MARGIN, y, LABEL_W - 10, ROW_H,
                   Qt.AlignVCenter, name)
        for i, (variant, size) in enumerate(
                [("outline", 24), ("solid", 24), ("mini", 20), ("outline", 48)]):
            pm = icons.icon(name, size=size, variant=variant,
                            color=color).pixmap(size, size)
            p.drawPixmap(x0 + i * CELL + (CELL - pm.width()) // 2,
                         cy - pm.height() // 2, pm)
        y += ROW_H


def main():
    app = QGuiApplication.instance() or QGuiApplication([])  # noqa: F841
    strips = [
        {"color": theme.Color.ICON_FG, "bg": theme.Color.BG,
         "text": theme.Color.TEXT, "text_sec": theme.Color.TEXT_SEC,
         "title": "Light themes — HeroIcons v2.2.0 (MIT)"},
        {"color": GraphiteTheme._TOKENS["ICON_FG"],
         "bg": GraphiteTheme._TOKENS["BG"],
         "text": GraphiteTheme._TOKENS["TEXT"],
         "text_sec": GraphiteTheme._TOKENS["TEXT_SEC"],
         "title": "Graphite — HeroIcons tinted by the theme"},
    ]

    width = MARGIN * 2 + LABEL_W + 4 * CELL
    height = GAP + sum(_height() + GAP for _ in strips)
    image = QImage(width, height, QImage.Format_ARGB32)
    image.fill(QColor("#d8dade"))

    painter = QPainter(image)
    y = GAP
    for strip in strips:
        _draw_strip(painter, QRect(0, int(y), width, _height()), **strip)
        y += _height() + GAP
    painter.end()
    image.save(OUT)
    print(f"OK: {OUT}  ({width}x{int(height)})")


if __name__ == "__main__":
    main()
