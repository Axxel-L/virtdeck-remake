"""Theme-aware icon layer backed by vendored HeroIcons v2 (MIT).

HeroIcons are single-color SVGs that use ``currentColor``. Qt's SVG renderer
does not apply ``currentColor`` from a widget palette reliably, so an icon is
rendered in four steps:

1. read the vendored SVG text for (semantic name, variant);
2. replace ``currentColor`` with the resolved theme color;
3. rasterize with :class:`QSvgRenderer` at ``size * devicePixelRatio``;
4. cache the resulting :class:`QIcon` per (name, variant, color, size, dpr).

``reset_icons()`` is called by the theme engine after activation, so a theme
switch repaints the cache with the new color tokens.

The VirtDeck logo is the one deliberate exception: HeroIcons ships no brand
mark, so the tray/app logo still comes from :mod:`virtdeck.ui.brand`.
"""

from __future__ import annotations

import json
import os
import re
from enum import Enum

from PySide6.QtCore import QByteArray, QRectF, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

from .theme import Color

ICON_SIZE = 24
_BASE_SIZE = ICON_SIZE  # base size; the theme engine changes it via set_base_size()

# Fixed icon size for compact controls (QPushButton / QToolButton / the main
# toolbar): does NOT follow the theme's icon base (VIRTDECK_ICON_SIZE scales
# content views — tree, command palette — while all the chrome stays at 24).
CONTROL_ICON_SIZE = 24

VARIANTS = ("outline", "solid", "mini")

_HERO_ROOT = os.path.join(os.path.dirname(__file__), "icons", "heroicons")
_MANIFEST_PATH = os.path.join(_HERO_ROOT, "manifest.json")

_MANIFEST: dict | None = None
_THEME_ICONS: dict = {}
_CACHE: dict[tuple, QIcon] = {}


class IconName(str, Enum):
    """Every semantic icon name the UI may request."""

    HOST = "host"
    NODE = "node"
    VM = "vm"
    CT = "ct"
    CONTAINER = "container"
    CLUSTER = "cluster"
    POOL = "pool"
    FOLDER = "folder"
    STORAGE = "storage"
    DISK = "disk"
    DATASTORE = "datastore"
    BACKUP = "backup"
    RESTORE = "restore"
    PBS = "pbs"
    ISO = "iso"
    TEMPLATE = "template"
    CLONE = "clone"
    NETWORK = "network"
    SNAPSHOT = "snapshot"
    MONITOR = "monitor"
    METRICS = "metrics"
    CONSOLE = "console"
    HA = "ha"
    TPM = "tpm"
    ABOUT = "about"
    OPTIONS = "options"
    SETTINGS = "settings"
    HISTORY = "history"
    TOKEN = "token"
    KEY = "key"
    REFRESH = "refresh"
    START = "start"
    STOP = "stop"
    SHUTDOWN = "shutdown"
    REBOOT = "reboot"
    RESET = "reset"
    RESUME = "resume"
    ADD = "add"
    REMOVE = "remove"
    UPLOAD = "upload"
    DOWNLOAD = "download"
    EXPORT = "export"
    IMPORT = "import"
    EXPAND = "expand"
    COLLAPSE = "collapse"
    MIGRATE = "migrate"
    SEARCH = "search"
    USB = "usb"
    PCI = "pci"
    HARDWARE = "hardware"
    SERIAL = "serial"
    SERVICES = "services"
    USER = "user"
    GROUP = "group"
    ROLE = "role"
    ACL = "acl"
    LOCK = "lock"
    UNLOCK = "unlock"
    THEME = "theme"
    LANGUAGE = "language"
    NOTIFICATIONS = "notifications"


def _manifest() -> dict:
    global _MANIFEST
    if _MANIFEST is None:
        try:
            with open(_MANIFEST_PATH, encoding="utf-8") as fh:
                _MANIFEST = json.load(fh)
        except (OSError, ValueError):
            _MANIFEST = {"icons": {}}
    return _MANIFEST


def set_base_size(size):
    """Base icon size (the theme engine applies theme.icon_size)."""
    global _BASE_SIZE
    _BASE_SIZE = int(size)


def base_size():
    """Current base icon size (24 px in all themes)."""
    return _BASE_SIZE


def init_icons():
    """Load the manifest eagerly (kept for the existing call sites)."""
    _manifest()


def reset_icons():
    """Drop the raster cache — after a theme change (redraw with new colors)."""
    _CACHE.clear()


def set_theme_icons(overrides):
    """SVG overrides of the active theme (partial; HeroIcons are the fallback)."""
    global _THEME_ICONS
    _THEME_ICONS = overrides or {}


def _name(name) -> str:
    return name.value if isinstance(name, IconName) else str(name)


def _screen_dpr():
    """Device pixel ratio of the primary screen (1.0 without an app)."""
    from PySide6.QtGui import QGuiApplication

    app = QGuiApplication.instance()
    if app is None:
        return 1.0
    screen = app.primaryScreen()
    return screen.devicePixelRatio() if screen is not None else 1.0


def _svg_path(hero: str, variant: str) -> str:
    return os.path.join(_HERO_ROOT, variant, hero + ".svg")


def _raw_svg(name: str, variant: str) -> str | None:
    """Vendored SVG text for a semantic name, or ``None`` when unknown."""
    override = _THEME_ICONS.get(name)
    if override:
        return override
    entry = _manifest().get("icons", {}).get(name)
    if not entry:
        return None
    hero = entry.get(variant) or entry.get("outline")
    if not hero:
        return None
    path = _svg_path(hero, variant)
    if not os.path.isfile(path):
        path = _svg_path(hero, "outline")
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return None


def _tint(svg: str, color: str) -> str:
    return svg.replace("currentColor", color)


def _render_pixmap(svg: str, size: int, dpr: float, opacity: float = 1.0) -> QPixmap:
    """Rasterize ``svg`` at ``size * dpr`` and tag the bitmap for HiDPI."""
    px = max(1, round(size * dpr))
    renderer = QSvgRenderer(QByteArray(svg.encode("utf-8")))
    pixmap = QPixmap(px, px)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    if opacity != 1.0:
        painter.setOpacity(opacity)
    # Render into the whole device rect, then tag the DPR. Tagging the
    # pixmap first made QSvgRenderer scale against the logical viewport,
    # so on 2x screens every glyph was clipped to a fragment.
    renderer.render(painter, QRectF(0, 0, px, px))
    painter.end()
    pixmap.setDevicePixelRatio(dpr)
    return pixmap


def _render_icon(svg: str, size: int, dpr: float, opacity: float = 1.0) -> QIcon:
    pixmap = _render_pixmap(svg, size, dpr, opacity)
    icon = QIcon()
    icon.addPixmap(pixmap, QIcon.Mode.Normal)
    icon.addPixmap(pixmap, QIcon.Mode.Active)
    if opacity != 1.0:
        icon.addPixmap(pixmap, QIcon.Mode.Disabled)
    else:
        # Qt only greys the icon at draw time when the style supports it;
        # ship an explicit faded bitmap so disabled menus/buttons are
        # consistently dimmed instead of keeping the enabled bitmap.
        icon.addPixmap(_render_pixmap(svg, size, dpr, 0.45),
                       QIcon.Mode.Disabled)
    return icon


def icon(name, size: int = 24, variant: str = "outline", color: str | None = None,
          disabled: bool = False, selected: bool = False) -> QIcon:
    """Return a HeroIcon for a semantic name, tinted for the active theme.

    ``selected`` is the checked/selected convention: the solid variant in the
    accent color. ``disabled`` renders the same shape at 50% opacity.
    """
    key_name = _name(name)
    if selected:
        variant = "solid"
        color = color or Color.ACCENT
    if variant not in VARIANTS:
        variant = "outline"
    color = color or Color.ICON_FG
    dpr = round(_screen_dpr(), 3)
    key = (key_name, variant, color, int(size), dpr, bool(disabled))
    cached = _CACHE.get(key)
    if cached is not None:
        return cached

    svg = _raw_svg(key_name, variant) or _raw_svg("about", "outline") or ""
    tinted = _tint(svg, color)
    result = _render_icon(tinted, int(size), dpr, 0.5 if disabled else 1.0)
    _CACHE[key] = result
    return result


def _status_color(status):
    if status in ("online", "running", "OK"):
        return Color.STATUS_OK
    if status in ("offline", "stopped", "error"):
        return Color.STATUS_ERR
    if status in ("paused", "warning"):
        return Color.STATUS_WARN
    return None


def _dot_geometry(tmpl: str):
    """(center, radius) of the status dot, proportional to the viewBox.

    The old pack reserved ~11% of the grid for the dot (r 14/128). The
    previous 4.5/24 radius covered a third of a HeroIcon and clipped at
    the bottom-right corner.
    """
    m = re.search(r'viewBox="0 0 (\d+(?:\.\d+)?)', tmpl)
    vb = float(m.group(1)) if m else 24.0
    return 0.855 * vb, 0.105 * vb


def _with_status_dot(svg: str, status: str, color: str) -> str:
    dot = _status_color(status)
    if dot is None:
        return svg
    cx, r = _dot_geometry(svg)
    stroke = max(1.0, r * 0.28)
    return svg.replace(
        "</svg>",
        f'<circle cx="{cx:.2f}" cy="{cx:.2f}" r="{r:.2f}" fill="{dot}" '
        f'stroke="{Color.ON_ACCENT}" stroke-width="{stroke:.2f}" '
        f'stroke-opacity="0.9"/></svg>',
    )


def _sized(scale):
    return max(10, round(_BASE_SIZE * scale))


def get_icon(name, status=None):
    """Backward-compatible accessor used across the UI.

    ``status`` overlays the same bottom-right status dot the old icon pack
    had (online/running = ok, offline/stopped = error, paused = warning).
    """
    key_name = _name(name)
    size = _sized(1.0)
    if not status or _status_color(status) is None:
        return icon(key_name, size=size)

    dpr = round(_screen_dpr(), 3)
    key = ("status", key_name, size, dpr, status)
    cached = _CACHE.get(key)
    if cached is not None:
        return cached
    svg = _raw_svg(key_name, "outline") or _raw_svg("about", "outline") or ""
    tinted = _tint(_with_status_dot(svg, status, Color.ICON_FG), Color.ICON_FG)
    result = _render_icon(tinted, size, dpr)
    _CACHE[key] = result
    return result


def get_pixmap(name, size):
    """Rasterize a named icon at an explicit pixel size (oversized chrome)."""
    key_name = _name(name)
    svg = _raw_svg(key_name, "outline")
    if svg is None:
        return QPixmap()
    return _render_pixmap(_tint(svg, Color.ICON_FG), int(size), _screen_dpr())


_LOADING = """<svg viewBox="0 0 16 16" xmlns="http://www.w3.org/2000/svg">
<circle cx="8" cy="8" r="5" fill="none" stroke="{b}" stroke-width="2"/>
<path d="M8 3 A5 5 0 0 1 13 8" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round"/>
</svg>"""


def _make_loading_icon(angle):
    svg = _LOADING.format(c=Color.ICON_FG, b=Color.BORDER).replace(
        '<path d="M8 3',
        f'<path transform="rotate({angle} 8 8)" d="M8 3'
    )
    return _render_icon(svg, _BASE_SIZE, _screen_dpr())


make_loading_icon = _make_loading_icon
