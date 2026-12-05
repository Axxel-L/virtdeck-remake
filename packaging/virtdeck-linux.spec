# -*- mode: python ; coding: utf-8 -*-
# PyInstaller onedir spec for Linux.
# Usage: pyinstaller packaging/virtdeck-linux.spec --noconfirm
import os

_root = os.path.dirname(SPECPATH)
_ui = os.path.join(_root, "virtdeck", "ui")
_hero = os.path.join(_ui, "icons", "heroicons")

a = Analysis(
    [os.path.join(_root, "virtdeck", "__main__.py")],
    pathex=[_root],
    binaries=[],
    datas=[
        (os.path.join(_ui, "i18n", "*.json"), "virtdeck/ui/i18n"),
        (os.path.join(_ui, "*.svg"), "virtdeck/ui"),
        (os.path.join(_ui, "brand_assets", "*.svg"), "virtdeck/ui/brand_assets"),
        (os.path.join(_hero, "manifest.json"), "virtdeck/ui/icons/heroicons"),
        (os.path.join(_hero, "outline", "*.svg"),
         "virtdeck/ui/icons/heroicons/outline"),
        (os.path.join(_hero, "solid", "*.svg"),
         "virtdeck/ui/icons/heroicons/solid"),
        (os.path.join(_hero, "mini", "*.svg"),
         "virtdeck/ui/icons/heroicons/mini"),
    ],
    hiddenimports=[
        "PySide6.QtCore",
        "PySide6.QtWidgets",
        "PySide6.QtGui",
        "PySide6.QtSvg",
        "proxmoxer",
        "proxmoxer.core",
        "proxmoxer.backends",
        "proxmoxer.backends.https",
        "proxmoxer.tools",
        "proxmoxer.tools.tasks",
        "keyring",
        "keyring.core",
        "keyring.backend",
        "keyring.backends",
        "keyring.backends.SecretService",
        "keyring.backends.chainer",
        "keyring.backends.fail",
        "keyring.backends.null",
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=["pyqtgraph.opengl", "OpenGL"],
    noarchive=False,
)

_console = os.path.join(_ui, "console", "novnc")
if os.path.isdir(_console):
    a.datas += Tree(_console, prefix="virtdeck/ui/console/novnc")

pyz = PYZ(a.pure, a.zipped_data, cipher=None)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="virtdeck",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="virtdeck",
)
