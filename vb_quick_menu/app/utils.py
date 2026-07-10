"""Utilities: favicon fetching, exe icon extraction, url normalization."""
from __future__ import annotations

import io
import os
import sys
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

import requests
from PIL import Image

from . import storage


DEFAULT_TIMEOUT = 6
USER_AGENT = "Mozilla/5.0 (VBQuickMenu/1.0)"


def normalize_url(url: str) -> str:
    """Ensure the URL has a scheme."""
    if not url:
        return url
    url = url.strip()
    if url.startswith(("http://", "https://", "file://", "ftp://")):
        return url
    return "https://" + url


def is_url(target: str) -> bool:
    if not target:
        return False
    t = target.strip()
    tl = t.lower()
    if tl.startswith(("http://", "https://", "file://", "ftp://")):
        return True
    # Reject obvious filesystem paths
    if t.startswith(("/", "\\", "~")) or (len(t) > 2 and t[1] == ":"):
        return False
    if os.path.exists(t):
        return False
    # host-like heuristic (contains a dot, no spaces)
    if "://" not in tl and "." in tl and " " not in tl:
        return True
    return False


def fetch_favicon(url: str) -> Optional[str]:
    """Best-effort favicon fetch. Returns saved path in icons cache or None."""
    try:
        url = normalize_url(url)
        parsed = urlparse(url)
        if not parsed.netloc:
            return None

        candidates = [
            f"https://www.google.com/s2/favicons?domain={parsed.netloc}&sz=128",
            f"{parsed.scheme}://{parsed.netloc}/favicon.ico",
            f"{parsed.scheme}://{parsed.netloc}/apple-touch-icon.png",
        ]

        for candidate in candidates:
            try:
                r = requests.get(
                    candidate,
                    timeout=DEFAULT_TIMEOUT,
                    headers={"User-Agent": USER_AGENT},
                    stream=True,
                )
                if r.status_code != 200 or not r.content:
                    continue
                img = Image.open(io.BytesIO(r.content))
                if img.mode not in ("RGBA", "RGB"):
                    img = img.convert("RGBA")
                # Skip tiny placeholder favicons from google when it falls back
                w, h = img.size
                if w < 8 or h < 8:
                    continue
                dest = storage.icons_dir() / f"{storage.new_id()}.png"
                img.save(dest, format="PNG")
                return str(dest)
            except Exception:
                continue
    except Exception:
        return None
    return None


def extract_exe_icon(exe_path: str) -> Optional[str]:
    """Extract the icon from a Windows .exe file. Windows-only.

    On non-Windows platforms, returns None (dev environment).
    """
    if not exe_path or not os.path.exists(exe_path):
        return None

    if not sys.platform.startswith("win"):
        return None

    try:
        import win32api  # type: ignore
        import win32con  # type: ignore
        import win32gui  # type: ignore
        import win32ui  # type: ignore

        large, small = win32gui.ExtractIconEx(exe_path, 0)
        if not large and not small:
            return None
        handle = large[0] if large else small[0]
        # Free the ones we don't use
        for h in large[1:] + small:
            try:
                win32gui.DestroyIcon(h)
            except Exception:
                pass

        ico_x = win32api.GetSystemMetrics(win32con.SM_CXICON)
        ico_y = win32api.GetSystemMetrics(win32con.SM_CYICON)

        hdc = win32ui.CreateDCFromHandle(win32gui.GetDC(0))
        hbmp = win32ui.CreateBitmap()
        hbmp.CreateCompatibleBitmap(hdc, ico_x, ico_y)
        memdc = hdc.CreateCompatibleDC()
        memdc.SelectObject(hbmp)
        memdc.DrawIcon((0, 0), handle)
        try:
            win32gui.DestroyIcon(handle)
        except Exception:
            pass

        bmpinfo = hbmp.GetInfo()
        bmpstr = hbmp.GetBitmapBits(True)
        img = Image.frombuffer(
            "RGBA",
            (bmpinfo["bmWidth"], bmpinfo["bmHeight"]),
            bmpstr,
            "raw",
            "BGRA",
            0,
            1,
        )
        dest = storage.icons_dir() / f"{storage.new_id()}.png"
        img.save(dest, format="PNG")
        return str(dest)
    except Exception:
        return None


def resolve_icon(target: str, link_type: str) -> Optional[str]:
    """Given a link target, try to auto-resolve an icon."""
    if link_type == "url" or is_url(target):
        return fetch_favicon(target)
    return extract_exe_icon(target)
