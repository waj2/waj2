"""Headless smoke tests for VB Quick Menu.

Runs the app under QT_QPA_PLATFORM=offscreen and exercises the core flows
(without hitting the network) to catch any Python/Qt regressions.
"""
from __future__ import annotations

import os
import sys
import shutil
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

# Point data folder at a temp dir so we don't touch real user data
_TMP = Path(tempfile.mkdtemp(prefix="vbqm_test_"))
os.environ["APPDATA"] = str(_TMP)
os.environ["XDG_CONFIG_HOME"] = str(_TMP)

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

from PySide6.QtWidgets import QApplication  # noqa: E402
from app import storage  # noqa: E402
from app.main_window import MainWindow  # noqa: E402


def main() -> int:
    _app = QApplication.instance() or QApplication(sys.argv)
    del _app  # keep-alive is not required in offscreen tests

    # 1) Fresh data should seed with a default "Favorites" group.
    data = storage.load_data()
    assert data["groups"], "Expected at least one seeded group"
    seeded_id = data["groups"][0]["id"]
    assert data["active_group_id"] == seeded_id, "Seeded group should be active"
    print("[ok] Fresh install seeds a default group.")

    # 2) Main window builds without exceptions.
    win = MainWindow()
    win.resize(1200, 780)
    assert win.data["groups"], "Main window should load groups"
    print("[ok] MainWindow initialised.")

    # 3) Programmatic add-group flow (bypass the modal dialog).
    new_group = {
        "id": storage.new_id(),
        "name": "Work",
        "background": {"type": "color", "value": "#122a3a"},
        "links": [],
    }
    win.data["groups"].append(new_group)
    win.data["active_group_id"] = new_group["id"]
    storage.save_data(win.data)
    win._refresh_group_strip()
    win._refresh_group_page()
    assert win._active_group()["name"] == "Work"
    print("[ok] Added and activated new group.")

    # 4) Add link.
    link = {
        "id": storage.new_id(),
        "name": "Local file",
        "caption": "readme",
        "target": str(BASE / "README.md"),
        "type": "app",
        "icon_path": None,
    }
    win._active_group()["links"].append(link)
    storage.save_data(win.data)
    win._refresh_group_page()
    print("[ok] Added a link to the group.")

    # 5) Rename group + change background.
    win._active_group()["name"] = "Work Space"
    win._active_group()["background"] = {"type": "color", "value": "#2b1720"}
    storage.save_data(win.data)
    win._refresh_group_strip()
    win._refresh_group_page()
    print("[ok] Renamed group and updated background.")

    # 6) Delete link then delete empty group.
    active = win._active_group()
    active["links"] = []
    storage.save_data(win.data)
    win._refresh_group_page()

    win.data["groups"] = [g for g in win.data["groups"] if g["id"] != active["id"]]
    win.data["active_group_id"] = win.data["groups"][0]["id"] if win.data["groups"] else None
    storage.save_data(win.data)
    win._refresh_group_strip()
    win._refresh_group_page()
    assert all(g["id"] != active["id"] for g in win.data["groups"])
    print("[ok] Deleted empty group.")

    # 7) Persistence: re-load storage and verify contents match.
    reloaded = storage.load_data()
    assert reloaded["groups"] == win.data["groups"]
    print("[ok] Data persisted correctly across load_data().")

    # Utility functions
    from app import utils
    assert utils.normalize_url("google.com") == "https://google.com"
    assert utils.normalize_url("https://x.com") == "https://x.com"
    assert utils.is_url("https://x.com") is True
    assert utils.is_url("/tmp/nope.exe") is False
    print("[ok] Utility helpers behave correctly.")

    # Cleanup
    win.close()
    shutil.rmtree(_TMP, ignore_errors=True)
    print("\nAll smoke tests passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
