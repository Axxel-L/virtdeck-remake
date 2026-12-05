"""HeroIcons color layer: every theme tints the same shape language.

The icon art is now HeroIcons (monochrome ``currentColor``); the color comes
from the theme's ``ICON_FG`` / ``ACCENT`` tokens. The ``ICON_*`` tokens stay
part of the theme contract (themes may still recolor them), but the renderer
does not depend on the old branded layer.
"""

from __future__ import annotations

from virtdeck.ui import icons
from virtdeck.ui.theme import Color, load_theme

ICON_TOKENS = ("ICON_FG", "ICON_BRAND", "ICON_BRAND_DEEP", "ICON_BRAND_SOFT",
               "ICON_OK", "ICON_ERR", "ICON_WARN", "ICON_POOL")


def _tokens(theme_id):
    from virtdeck.plugins import get_registry

    return get_registry().get_theme(theme_id).tokens()


def test_every_builtin_theme_defines_the_icon_layer():
    for tid in ("light", "breeze", "breeze_dark", "oxygen", "graphite",
                "system"):
        tokens = _tokens(tid)
        for name in ICON_TOKENS:
            assert name in tokens, (tid, name)


def test_default_icons_follow_the_theme_foreground(qapp):
    try:
        load_theme("light", persist=False)
        light = icons.icon("host")
        light_color = Color.ICON_FG
        load_theme("graphite", persist=False)
        assert Color.ICON_FG != light_color
        assert icons.icon("host").cacheKey() != light.cacheKey()
    finally:
        load_theme("light", persist=False)
        icons.reset_icons()


def test_selected_icons_use_the_accent_color(qapp):
    try:
        load_theme("light", persist=False)
        selected = icons.icon("cluster", selected=True)
        accent = icons.icon("cluster", variant="solid", color=Color.ACCENT)
        assert selected.cacheKey() == accent.cacheKey()
    finally:
        icons.reset_icons()


def test_theme_overrides_are_fallbacks_only(qapp):
    assert not icons._THEME_ICONS
    icons.set_theme_icons({"host": '<svg viewBox="0 0 24 24">'
                                   '<path d="M0 0h24v24H0z" fill="currentColor"/>'
                                   '</svg>'})
    try:
        assert not icons.icon("host").isNull()
    finally:
        icons.set_theme_icons(None)
        icons.reset_icons()
