"""Capture PNG screenshots of the app under offscreen Qt for design review."""
import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
_TMP = tempfile.mkdtemp(prefix="vbqm_shot_")
os.environ["APPDATA"] = _TMP
os.environ["XDG_CONFIG_HOME"] = _TMP

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

from PySide6.QtCore import Qt, QTimer  # noqa
from PySide6.QtWidgets import QApplication  # noqa
from app import storage  # noqa
from app.main_window import MainWindow  # noqa
from app.dialogs import LinkDialog, GroupDialog  # noqa

OUT = BASE / "dist_examples"
OUT.mkdir(exist_ok=True)


def shoot(widget, name):
    widget.repaint()
    QApplication.processEvents()
    pm = widget.grab()
    path = OUT / f"{name}.png"
    pm.save(str(path))
    print(f"saved {path}")


def main() -> int:
    _app = QApplication.instance() or QApplication(sys.argv)
    del _app

    # Seed richer sample data
    data = storage.load_data()
    if len(data["groups"]) < 2:
        data["groups"].append({
            "id": storage.new_id(),
            "name": "Work",
            "background": {"type": "color", "value": "#122a3a"},
            "links": [
                {"id": storage.new_id(), "name": "Gmail",  "caption": "Inbox", "target": "https://mail.google.com", "type": "url", "icon_path": None},
                {"id": storage.new_id(), "name": "Slack",  "caption": "Team chat", "target": "https://slack.com", "type": "url", "icon_path": None},
                {"id": storage.new_id(), "name": "Notion", "caption": "Docs",  "target": "https://notion.so", "type": "url", "icon_path": None},
                {"id": storage.new_id(), "name": "Jira",   "caption": "Tickets", "target": "https://atlassian.com", "type": "url", "icon_path": None},
                {"id": storage.new_id(), "name": "Figma",  "caption": "Design",  "target": "https://figma.com", "type": "url", "icon_path": None},
                {"id": storage.new_id(), "name": "VS Code","caption": "Editor",  "target": "C:/Program Files/Microsoft VS Code/Code.exe", "type": "app", "icon_path": None},
            ],
        })
        data["groups"].append({
            "id": storage.new_id(),
            "name": "Media",
            "background": {"type": "color", "value": "#2b1720"},
            "links": [
                {"id": storage.new_id(), "name": "YouTube", "caption": "Videos",  "target": "https://youtube.com", "type": "url", "icon_path": None},
                {"id": storage.new_id(), "name": "Spotify", "caption": "Music",   "target": "https://spotify.com", "type": "url", "icon_path": None},
                {"id": storage.new_id(), "name": "Netflix", "caption": "Movies",  "target": "https://netflix.com", "type": "url", "icon_path": None},
            ],
        })
        storage.save_data(data)

    win = MainWindow()
    win.resize(1280, 820)
    win.show()
    QApplication.processEvents()
    shoot(win, "01_main_favorites")

    # Switch to Work group
    work = win.data["groups"][1]
    win._set_active_group(work["id"])
    QApplication.processEvents()
    shoot(win, "02_main_work")

    # Media group
    media = win.data["groups"][2]
    win._set_active_group(media["id"])
    QApplication.processEvents()
    shoot(win, "03_main_media")

    # Link dialog
    dlg = LinkDialog(parent=win)
    dlg.resize(560, 500)
    dlg.show()
    QApplication.processEvents()
    shoot(dlg, "04_dialog_add_link")
    dlg.close()

    # Group dialog
    gdlg = GroupDialog(group=work, parent=win)
    gdlg.resize(600, 480)
    gdlg.show()
    QApplication.processEvents()
    shoot(gdlg, "05_dialog_edit_group")
    gdlg.close()

    return 0


if __name__ == "__main__":
    sys.exit(main())
