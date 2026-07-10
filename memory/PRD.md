# PRD — VB Quick Menu (Speed Dial)

## Original problem statement (Arabic)
تطبيق شخصي: **VB Quick Menu (Speed Dial)** — تطبيق EXE يعمل تحت ويندوز 10/11 (ليس ويب).
- إنشاء قروبات بأسماء (Group name).
- داخل كل قروب: خلفية قابلة للتغيير، وربط أي موقع أو تطبيق كأيقونات قابلة للضغط.
- Caption اختياري لكل رابط.
- تعديل/إلغاء رابط، إعادة تسمية القروب، حذف القروب بعد تفريغه.
- تصفح صفحة القروب (أعلى/أسفل).
- الواجهة الرئيسية: أيقونات القروبات فقط. اختيار قروب يفتح صفحته.
- في أعلى صفحة القروب: أيقونات قروبات للتنقل السريع.
- حفظ فوري: أي تعديل يجب أن يبقى بعد إعادة التشغيل.
- بدون تسجيل دخول (يعمل من الجهاز، ليس من الإنترنت).
- يعمل على ويندوز 10/11 مع ملف Installer.

## Architecture
- **Language / Framework**: Python 3.10+ · PySide6 (Qt 6, LGPL).
- **Persistence**: Local JSON file at `%APPDATA%\VBQuickMenu\data.json` (`~/.config/VBQuickMenu/` on Linux/Mac dev).
- **Assets cache**: `icons/` and `backgrounds/` sub-folders alongside `data.json`.
- **Packaging**: PyInstaller onefile → `dist\VBQuickMenu.exe`.
- **Installer**: Inno Setup 6 script (bilingual EN/AR) → `dist_installer\VBQuickMenu-Setup-1.0.0.exe`.
- **Icons**: favicon auto-fetch via Google S2 + direct site probe; EXE icon extraction via pywin32 (Windows only, graceful fallback elsewhere).
- **UI aesthetic**: warm charcoal + amber accent (deliberately non-generic — no purple gradients).

## User persona
Windows power-user who wants a personal, offline "speed-dial" launcher grouping websites and installed apps by context (Work, Media, Personal, …). No accounts, no cloud, everything on-device.

## Core requirements (static)
1. Create / rename / delete groups (delete blocked while group has links).
2. Add / edit / delete links inside a group (URL or `.exe`/file).
3. Optional caption per link.
4. Change group background (10 preset colors or user-picked image).
5. Auto-fetch link icon (favicon or EXE icon) with manual override.
6. Vertical scroll with ▲ / ▼ buttons on the group page for browsing many links.
7. Top strip shows all groups as tabs; active tab highlighted.
8. Persist all changes immediately (atomic write to JSON).
9. Launches on Windows 10 / 11 as a single EXE, no login.
10. Installer (Inno Setup) with desktop / start-menu shortcuts.

## What's been implemented — 2026-01
- Complete PySide6 desktop app (`main.py` + `app/` package).
- Top bar with title + horizontal scrollable group tabs and **+ New Group** button.
- Group page with header (name + count), ▲/▼ scroll, **Group settings**, **Delete group**, **+ Add Link**.
- Link cards (grid, 4 columns) with icon tile, name, caption; right-click → Edit / Delete; left-click → open in browser or `os.startfile`.
- Add/Edit Link dialog: URL vs App, target file browser, name, caption, icon (auto-fetch / pick / clear).
- Add/Edit Group dialog: name + 10 preset color swatches + custom image + live preview.
- Storage layer: atomic JSON writes to `%APPDATA%\VBQuickMenu`, seeded default group on first run, asset caching.
- Utilities: URL normaliser, favicon fetcher (3 fallback strategies), Windows EXE icon extractor via pywin32.
- Placeholder app icon generator (`build_tools/make_icon.py`) producing `.ico` (multi-size) and `.png`.
- PyInstaller spec (`vbquickmenu.spec`) — onefile Windows EXE, includes `resources/`.
- Inno Setup script (`installer.iss`) — bilingual EN/AR, desktop + start-menu shortcuts, keeps user data on uninstall.
- One-click build batch (`build_windows.bat`).
- Headless test suite (`smoke_test.py`) — 8 assertions covering seed, CRUD groups/links, persistence, utility helpers. All pass.
- Screenshot generator (`screenshot_test.py`) — 5 visual samples in `dist_examples/`.
- Bilingual README (Arabic + English) with usage + build instructions.

## Verified
- `python smoke_test.py` → all 8 checks pass.
- `pyinstaller build_tools/vbquickmenu.spec --clean --noconfirm` → builds successfully (Linux ELF confirms spec validity; identical spec produces `.exe` on Windows).
- Ruff lint on the whole tree → 0 errors.

## Prioritized backlog

### P1 — nice-to-have next
- Reorder links via drag-and-drop.
- Search / filter within a group.
- Import / export data.json.
- Global hotkey to summon the window.

### P2 — future
- Right-click on a group tab → quick rename / delete.
- Portable mode (data.json next to EXE if writable).
- Themes (light + additional accent colors).
- Multi-monitor placement memory.

## Known limitations
- Favicon auto-fetch requires an internet connection (optional feature).
- EXE icon extraction returns None on non-Windows platforms (dev-only degradation).
- Final `.exe` must be built on a Windows machine (or via Wine/CI runner) — PyInstaller doesn't cross-compile.

## Files map
```
/app/vb_quick_menu/
├── main.py
├── requirements.txt
├── smoke_test.py
├── screenshot_test.py
├── README.md
├── app/{__init__,storage,utils,styles,dialogs,group_page,main_window}.py
├── resources/icons/{app.png,app.ico}
├── build_tools/{make_icon.py,vbquickmenu.spec,installer.iss,build_windows.bat}
└── dist_examples/*.png   (5 UI screenshots)
```

## Next action items
- Run `build_tools\build_windows.bat` on a Windows 10/11 machine to produce `dist\VBQuickMenu.exe`.
- (Optional) install Inno Setup 6 and run `iscc build_tools\installer.iss` to produce the setup wizard.
