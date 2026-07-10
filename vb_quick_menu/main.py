"""VB Quick Menu (Speed Dial) - entry point.

Run with:  python main.py
Build EXE: see build_tools/vbquickmenu.spec  and  build_tools/build_windows.bat
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

# Ensure package import works both when run as script and when frozen
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from app.main_window import MainWindow  # noqa: E402


def _icon_path() -> str | None:
    """Locate the app icon whether we're running from source or from PyInstaller."""
    candidates = [
        BASE_DIR / "resources" / "icons" / "app.ico",
        BASE_DIR / "resources" / "icons" / "app.png",
    ]
    if getattr(sys, "frozen", False):
        # PyInstaller bundle
        meipass = Path(getattr(sys, "_MEIPASS", BASE_DIR))
        candidates.extend([
            meipass / "resources" / "icons" / "app.ico",
            meipass / "resources" / "icons" / "app.png",
        ])
    for c in candidates:
        if c.exists():
            return str(c)
    return None


def main() -> int:
    # High-DPI is on by default in Qt 6 — no attribute needed.
    app = QApplication(sys.argv)
    app.setApplicationName("VB Quick Menu")
    app.setOrganizationName("VB Quick Menu")

    icon = _icon_path()
    if icon:
        app.setWindowIcon(QIcon(icon))

    win = MainWindow()
    if icon:
        win.setWindowIcon(QIcon(icon))
    win.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
