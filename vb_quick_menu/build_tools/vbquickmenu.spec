# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for VB Quick Menu.

Run on Windows:
    pyinstaller build_tools/vbquickmenu.spec --clean --noconfirm

Output:
    dist/VBQuickMenu/VBQuickMenu.exe        (folder build)
    dist/VBQuickMenu.exe                    (one-file build - see 'onefile' flag below)
"""
import os
from pathlib import Path

# --- Config ---
ONEFILE = True   # Set to False for a folder build (faster startup, larger footprint).
APP_NAME = "VBQuickMenu"

ROOT = Path(os.path.abspath(os.path.dirname(SPEC))).parent
ICON = str(ROOT / "resources" / "icons" / "app.ico")

datas = [
    (str(ROOT / "resources"), "resources"),
]

hidden = [
    "PySide6.QtCore",
    "PySide6.QtGui",
    "PySide6.QtWidgets",
    "PIL._tkinter_finder",
]

block_cipher = None

a = Analysis(
    [str(ROOT / "main.py")],
    pathex=[str(ROOT)],
    binaries=[],
    datas=datas,
    hiddenimports=hidden,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["tkinter", "unittest"],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

if ONEFILE:
    exe = EXE(
        pyz,
        a.scripts,
        a.binaries,
        a.zipfiles,
        a.datas,
        [],
        name=APP_NAME,
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=False,
        upx_exclude=[],
        runtime_tmpdir=None,
        console=False,
        disable_windowed_traceback=False,
        argv_emulation=False,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
        icon=ICON,
    )
else:
    exe = EXE(
        pyz,
        a.scripts,
        [],
        exclude_binaries=True,
        name=APP_NAME,
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=False,
        console=False,
        disable_windowed_traceback=False,
        argv_emulation=False,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
        icon=ICON,
    )
    coll = COLLECT(
        exe,
        a.binaries,
        a.zipfiles,
        a.datas,
        strip=False,
        upx=False,
        upx_exclude=[],
        name=APP_NAME,
    )
