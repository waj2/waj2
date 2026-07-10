"""Storage layer: load/save JSON data to user AppData folder.

Data is persisted to:
  Windows: %APPDATA%\\VBQuickMenu\\data.json
  Linux/Mac: ~/.config/VBQuickMenu/data.json

Assets (icons, backgrounds) are cached alongside.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import uuid
from pathlib import Path
from typing import Optional


APP_FOLDER_NAME = "VBQuickMenu"


def user_data_dir() -> Path:
    """Return the app data folder, creating it if missing."""
    if sys.platform.startswith("win"):
        base = os.environ.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")
    elif sys.platform == "darwin":
        base = str(Path.home() / "Library" / "Application Support")
    else:
        base = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    folder = Path(base) / APP_FOLDER_NAME
    (folder / "icons").mkdir(parents=True, exist_ok=True)
    (folder / "backgrounds").mkdir(parents=True, exist_ok=True)
    return folder


def data_file() -> Path:
    return user_data_dir() / "data.json"


def icons_dir() -> Path:
    return user_data_dir() / "icons"


def backgrounds_dir() -> Path:
    return user_data_dir() / "backgrounds"


DEFAULT_DATA = {
    "version": 1,
    "active_group_id": None,
    "groups": [],
}


def new_id() -> str:
    return uuid.uuid4().hex[:12]


def load_data() -> dict:
    """Load JSON data, creating defaults on first run."""
    path = data_file()
    if not path.exists():
        # Seed with a friendly starter group so the UI isn't empty
        starter_id = new_id()
        data = {
            "version": 1,
            "active_group_id": starter_id,
            "groups": [
                {
                    "id": starter_id,
                    "name": "Favorites",
                    "background": {"type": "color", "value": "#1f2937"},
                    "links": [
                        {
                            "id": new_id(),
                            "name": "Google",
                            "caption": "Search the web",
                            "target": "https://www.google.com",
                            "type": "url",
                            "icon_path": None,
                        },
                        {
                            "id": new_id(),
                            "name": "YouTube",
                            "caption": "Videos & music",
                            "target": "https://www.youtube.com",
                            "type": "url",
                            "icon_path": None,
                        },
                        {
                            "id": new_id(),
                            "name": "GitHub",
                            "caption": "Code repository",
                            "target": "https://github.com",
                            "type": "url",
                            "icon_path": None,
                        },
                    ],
                }
            ],
        }
        save_data(data)
        return data

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        # Basic shape validation
        data.setdefault("version", 1)
        data.setdefault("active_group_id", None)
        data.setdefault("groups", [])
        return data
    except (json.JSONDecodeError, OSError):
        # Corrupted file — back it up and start fresh.
        backup = path.with_suffix(".bak")
        try:
            shutil.copy(path, backup)
        except OSError:
            pass
        save_data(DEFAULT_DATA)
        return json.loads(json.dumps(DEFAULT_DATA))


def save_data(data: dict) -> None:
    """Atomic-ish save (write to tmp, replace)."""
    path = data_file()
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)


def copy_to_cache(src: str, subfolder: str) -> Optional[str]:
    """Copy a user-chosen file (icon/background) into our data folder.

    Returns absolute path of the copied file, or None on failure.
    """
    if not src or not os.path.exists(src):
        return None
    target_dir = user_data_dir() / subfolder
    target_dir.mkdir(parents=True, exist_ok=True)
    ext = Path(src).suffix.lower() or ".png"
    dest = target_dir / f"{new_id()}{ext}"
    try:
        shutil.copy(src, dest)
        return str(dest)
    except OSError:
        return None
