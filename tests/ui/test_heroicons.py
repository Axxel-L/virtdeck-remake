"""HeroIcons v2 migration: assets, tinting, cache and HiDPI rendering."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from PySide6.QtGui import QIcon

from virtdeck.ui import icons
from virtdeck.ui.theme import Color, load_theme

ROOT = Path(icons.__file__).parent / "icons" / "heroicons"


@pytest.fixture(autouse=True)
def _reset_after():
    icons.reset_icons()
    yield
    icons.reset_icons()
    from PySide6.QtGui import QGuiApplication

    if QGuiApplication.instance() is not None:
        load_theme("light", persist=False)


def _manifest():
    return json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))


def test_manifest_records_heroicons_version_and_license():
    manifest = _manifest()
    assert manifest["version"] == "2.2.0"
    assert manifest["license"] == "MIT"
    assert "heroicons" in manifest["source"]


def test_every_icon_name_resolves_to_an_existing_svg():
    manifest = _manifest()["icons"]
    for name in icons.IconName:
        assert name.value in manifest, name.value
        for variant in icons.VARIANTS:
            hero = manifest[name.value][variant]
            path = ROOT / variant / f"{hero}.svg"
            assert path.is_file(), (name.value, variant, path)
            text = path.read_text(encoding="utf-8")
            assert "currentColor" in text, (name.value, variant)


def test_icon_returns_non_null_for_outline_and_solid(qapp):
    for name in icons.IconName:
        for variant in ("outline", "solid"):
            icon = icons.icon(name, size=24, variant=variant)
            assert not icon.isNull(), (name, variant)
            assert icon.availableSizes(), (name, variant)


def test_selected_uses_solid_accent(qapp):
    normal = icons.icon("start", size=24, variant="outline")
    selected = icons.icon("start", size=24, selected=True)
    assert not selected.isNull()
    assert normal.cacheKey() != selected.cacheKey()


def test_cache_is_keyed_by_name_variant_color_size_and_dpr(qapp):
    icons.reset_icons()
    first = icons.icon("host", size=24, variant="outline")
    again = icons.icon("host", size=24, variant="outline")
    assert first is again
    assert len(icons._CACHE) == 1

    icons.icon("host", size=24, variant="solid")
    icons.icon("host", size=24, variant="outline", color="#123456")
    assert len(icons._CACHE) == 3


def test_reset_icons_clears_the_cache(qapp):
    icons.icon("vm")
    assert icons._CACHE
    icons.reset_icons()
    assert not icons._CACHE


def test_theme_change_recolors_the_cache(qapp):
    load_theme("light", persist=False)
    light = icons.icon("vm")
    light_color = Color.ICON_FG
    load_theme("graphite", persist=False)
    assert Color.ICON_FG != light_color
    dark = icons.icon("vm")
    assert light.cacheKey() != dark.cacheKey()
    assert not dark.isNull()


def test_renders_crisply_at_16_20_24_and_2x(qapp):
    for size in (16, 20, 24):
        pixmap = icons.get_pixmap("storage", size)
        assert pixmap.width() == size
        assert pixmap.height() == size

    pixmap = icons._render_pixmap(
        icons._tint(icons._raw_svg("storage", "outline"), Color.ICON_FG),
        24, 2.0,
    )
    assert pixmap.width() == 48
    assert pixmap.devicePixelRatio() == 2.0


def test_disabled_is_rendered_at_half_opacity(qapp):
    enabled = icons._render_pixmap(
        icons._tint(icons._raw_svg("start", "outline"), Color.ICON_FG), 24, 1.0)
    disabled = icons._render_pixmap(
        icons._tint(icons._raw_svg("start", "outline"), Color.ICON_FG), 24, 1.0,
        opacity=0.5,
    )
    enabled_alpha = sum(
        enabled.toImage().pixelColor(x, y).alpha()
        for x in range(enabled.width()) for y in range(enabled.height())
    )
    disabled_alpha = sum(
        disabled.toImage().pixelColor(x, y).alpha()
        for x in range(disabled.width()) for y in range(disabled.height())
    )
    assert 0 < disabled_alpha < enabled_alpha


def test_status_dot_overlay_differs_from_plain_icon(qapp):
    plain = icons.get_icon("vm")
    running = icons.get_icon("vm", status="running")
    assert plain.cacheKey() != running.cacheKey()
    assert not running.isNull()


def test_legacy_icon_pack_is_gone():
    ui_dir = Path(icons.__file__).parent
    assert not (ui_dir / "icons_pack").exists()


def test_2x_render_is_centered_and_not_clipped(qapp):
    """Retina regression: tagging DPR before painting clipped every glyph.

    The 2x glyph used to be rendered against the logical viewport, so a
    24px icon showed only the top-left slice of a 48px drawing.
    """
    svg = icons._tint(icons._raw_svg("add", "outline"), Color.ICON_FG)
    pixmap = icons._render_pixmap(svg, 24, 2.0)
    image = pixmap.toImage()
    coords = [
        (x, y)
        for y in range(image.height())
        for x in range(image.width())
        if image.pixelColor(x, y).alpha() > 20
    ]
    assert coords
    xs = [x for x, _ in coords]
    ys = [y for _, y in coords]
    left = min(xs)
    right = image.width() - 1 - max(xs)
    top = min(ys)
    bottom = image.height() - 1 - max(ys)
    assert abs(left - right) <= 2, (left, right)
    assert abs(top - bottom) <= 2, (top, bottom)
    assert min(left, right) > 0


def test_status_dot_fits_inside_the_viewbox(qapp):
    """The dot must not cover a third of a 24px icon nor clip at the edge."""
    svg = icons._with_status_dot(
        icons._raw_svg("vm", "outline"), "running", Color.ICON_FG)
    match = re.search(
        r'<circle cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)"', svg)
    assert match
    cx, cy, radius = (float(g) for g in match.groups())
    stroke = max(1.0, radius * 0.28)
    assert cx == cy
    assert radius <= 3.0
    assert cx - radius - stroke / 2 > 0
    assert cx + radius + stroke / 2 <= 24.0


def test_disabled_mode_is_not_the_enabled_bitmap(qapp):
    """No explicit Disabled pixmap: Qt generates the faded variant."""
    normal = icons.icon("start", size=24, variant="outline")
    enabled = normal.pixmap(24, QIcon.Mode.Normal)
    disabled = normal.pixmap(24, QIcon.Mode.Disabled)
    assert not disabled.isNull()

    def alpha_sum(pixmap):
        image = pixmap.toImage()
        return sum(
            image.pixelColor(x, y).alpha()
            for y in range(image.height())
            for x in range(image.width())
        )

    assert alpha_sum(disabled) < alpha_sum(enabled)


def test_unknown_name_falls_back_to_an_information_icon(qapp):
    fallback = icons.icon("definitely-not-an-icon")
    assert not fallback.isNull()
