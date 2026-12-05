# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec for the macOS .app bundle.
# Usage: pyinstaller packaging/virtdeck-macos.spec --noconfirm
import os
import re

# SPECPATH is the directory containing this spec file (packaging/).
_root = os.path.dirname(SPECPATH)
_version = "0.0.0"
try:
    with open(os.path.join(_root, "virtdeck", "__init__.py"),
              encoding="utf-8") as _fh:
        _m = re.search(r'__version__\s*=\s*"([^"]+)"', _fh.read())
        if _m:
            _version = _m.group(1)
except OSError:
    pass

block_cipher = None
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
        "proxmoxer.backends.local",
        "proxmoxer.backends.command_base",
        "proxmoxer.backends.openssh",
        "proxmoxer.backends.ssh_paramiko",
        "proxmoxer.tools",
        "proxmoxer.tools.tasks",
        "proxmoxer.tools.files",
        "keyring",
        "keyring.core",
        "keyring.backend",
        "keyring.backends",
        "keyring.backends.macOS",
        "keyring.backends.chainer",
        "keyring.backends.fail",
        "keyring.backends.null",
        "keyring.util",
        "keyring.util.platform_",
        "keyring.errors",
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=["pyqtgraph.opengl", "OpenGL"],
    cipher=block_cipher,
    noarchive=False,
)

# The built-in noVNC console ships as a directory tree of JS/CSS/HTML.
_console = os.path.join(_ui, "console", "novnc")
if os.path.isdir(_console):
    a.datas += Tree(_console, prefix="virtdeck/ui/console/novnc")

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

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
    name="VirtDeck",
)

app = BUNDLE(
    coll,
    name="VirtDeck.app",
    icon=os.path.join(_root, "packaging", "virtdeck.icns"),
    bundle_identifier="io.github.axxel-l.virtdeck",
    version=_version,
    info_plist={
        "CFBundleName": "VirtDeck",
        "CFBundleDisplayName": "VirtDeck",
        "CFBundleShortVersionString": _version,
        "CFBundleVersion": _version,
        "CFBundleIdentifier": "io.github.axxel-l.virtdeck",
        "NSHighResolutionCapable": True,
        "LSMinimumSystemVersion": "11.0",
        "CFBundleIconFile": "virtdeck.icns",
        "NSHumanReadableCopyright": (
            "GPL-3.0. Derivative of mcluremail/virtdeck."
        ),
    },
)
