"""Dialogs: Add/Edit Link, Group settings (rename + background)."""
from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from PySide6.QtCore import Qt, QSize, QThread, Signal
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QComboBox,
    QFileDialog,
    QMessageBox,
    QWidget,
    QGridLayout,
    QFrame,
    QSizePolicy,
)

from . import storage, utils
from .styles import PRESET_BACKGROUNDS, COLORS


ICON_SIZE = 56


class _IconResolveWorker(QThread):
    """Background worker that resolves an icon so the UI doesn't freeze."""

    finished_ok = Signal(str)
    failed = Signal()

    def __init__(self, target: str, link_type: str, parent=None):
        super().__init__(parent)
        self.target = target
        self.link_type = link_type

    def run(self) -> None:  # noqa: D401
        path = utils.resolve_icon(self.target, self.link_type)
        if path:
            self.finished_ok.emit(path)
        else:
            self.failed.emit()


def _field_label(text: str) -> QLabel:
    lbl = QLabel(text)
    lbl.setObjectName("FieldLabel")
    return lbl


class LinkDialog(QDialog):
    """Add or edit a single link (URL or app path)."""

    def __init__(self, link: Optional[dict] = None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Link" if link else "Add Link")
        self.setModal(True)
        self.setMinimumWidth(520)
        self._icon_path: Optional[str] = link.get("icon_path") if link else None
        self._worker: Optional[_IconResolveWorker] = None
        self._is_edit = link is not None
        self._original = link

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 26, 28, 24)
        root.setSpacing(18)

        # Title block
        title_wrap = QVBoxLayout()
        title_wrap.setSpacing(4)
        sub = QLabel("LINK CONFIGURATION")
        sub.setObjectName("DialogSubtitle")
        title = QLabel("Edit Link" if link else "New Link")
        title.setObjectName("DialogTitle")
        title_wrap.addWidget(sub)
        title_wrap.addWidget(title)
        root.addLayout(title_wrap)

        # Type + Target row
        row_type = QHBoxLayout()
        row_type.setSpacing(12)

        col_type = QVBoxLayout()
        col_type.setSpacing(6)
        col_type.addWidget(_field_label("TYPE"))
        self.type_combo = QComboBox()
        self.type_combo.addItem("Website (URL)", "url")
        self.type_combo.addItem("Application (.exe / file)", "app")
        self.type_combo.setProperty("test_id", "link-type-select")
        col_type.addWidget(self.type_combo)
        row_type.addLayout(col_type, 1)

        root.addLayout(row_type)

        # Target
        col_target = QVBoxLayout()
        col_target.setSpacing(6)
        col_target.addWidget(_field_label("TARGET"))
        target_row = QHBoxLayout()
        target_row.setSpacing(8)
        self.target_edit = QLineEdit()
        self.target_edit.setPlaceholderText("https://example.com  or  C:\\Program Files\\App\\app.exe")
        self.target_edit.setProperty("test_id", "link-target-input")
        self.browse_btn = QPushButton("Browse…")
        self.browse_btn.setObjectName("GhostBtn")
        self.browse_btn.clicked.connect(self._browse_target)
        target_row.addWidget(self.target_edit, 1)
        target_row.addWidget(self.browse_btn)
        col_target.addLayout(target_row)
        root.addLayout(col_target)

        # Name
        col_name = QVBoxLayout()
        col_name.setSpacing(6)
        col_name.addWidget(_field_label("DISPLAY NAME"))
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("e.g. GitHub, Chrome, News Site…")
        self.name_edit.setProperty("test_id", "link-name-input")
        col_name.addWidget(self.name_edit)
        root.addLayout(col_name)

        # Caption
        col_caption = QVBoxLayout()
        col_caption.setSpacing(6)
        col_caption.addWidget(_field_label("CAPTION  (OPTIONAL)"))
        self.caption_edit = QLineEdit()
        self.caption_edit.setPlaceholderText("Short description of the link")
        self.caption_edit.setProperty("test_id", "link-caption-input")
        col_caption.addWidget(self.caption_edit)
        root.addLayout(col_caption)

        # Icon row
        icon_row = QHBoxLayout()
        icon_row.setSpacing(14)
        self.icon_preview = QLabel()
        self.icon_preview.setFixedSize(ICON_SIZE, ICON_SIZE)
        self.icon_preview.setAlignment(Qt.AlignCenter)
        self.icon_preview.setStyleSheet(
            f"background-color: {COLORS['bg_input']}; border: 1px solid {COLORS['border']}; border-radius: 12px;"
        )
        icon_row.addWidget(self.icon_preview)

        icon_actions = QVBoxLayout()
        icon_actions.setSpacing(6)
        icon_actions.addWidget(_field_label("ICON"))
        icon_btn_row = QHBoxLayout()
        icon_btn_row.setSpacing(6)
        self.auto_btn = QPushButton("Auto-fetch")
        self.auto_btn.setObjectName("IconBtn")
        self.auto_btn.clicked.connect(self._auto_fetch_icon)
        self.pick_icon_btn = QPushButton("Pick file…")
        self.pick_icon_btn.setObjectName("IconBtn")
        self.pick_icon_btn.clicked.connect(self._pick_icon)
        self.clear_icon_btn = QPushButton("Clear")
        self.clear_icon_btn.setObjectName("IconBtn")
        self.clear_icon_btn.clicked.connect(self._clear_icon)
        icon_btn_row.addWidget(self.auto_btn)
        icon_btn_row.addWidget(self.pick_icon_btn)
        icon_btn_row.addWidget(self.clear_icon_btn)
        icon_btn_row.addStretch(1)
        icon_actions.addLayout(icon_btn_row)
        icon_row.addLayout(icon_actions, 1)
        root.addLayout(icon_row)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)
        btn_row.addStretch(1)
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setObjectName("GhostBtn")
        self.cancel_btn.clicked.connect(self.reject)
        self.save_btn = QPushButton("Save Link")
        self.save_btn.setObjectName("PrimaryBtn")
        self.save_btn.clicked.connect(self._on_save)
        btn_row.addWidget(self.cancel_btn)
        btn_row.addWidget(self.save_btn)
        root.addLayout(btn_row)

        # Preload existing values
        if link:
            idx = 0 if link.get("type", "url") == "url" else 1
            self.type_combo.setCurrentIndex(idx)
            self.target_edit.setText(link.get("target", ""))
            self.name_edit.setText(link.get("name", ""))
            self.caption_edit.setText(link.get("caption", ""))
            self._refresh_icon_preview()

    # ---------- helpers ----------
    def _browse_target(self) -> None:
        if self.type_combo.currentData() == "app":
            path, _ = QFileDialog.getOpenFileName(
                self, "Choose application or file", "",
                "Executables (*.exe *.bat *.cmd);;All files (*)",
            )
        else:
            # For URL type, allow picking a local HTML file too
            path, _ = QFileDialog.getOpenFileName(
                self, "Choose file", "", "All files (*)"
            )
        if path:
            self.target_edit.setText(path)
            if not self.name_edit.text().strip():
                # Suggest a name from the file
                self.name_edit.setText(Path(path).stem)

    def _pick_icon(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Choose icon image", "",
            "Images (*.png *.jpg *.jpeg *.ico *.bmp *.gif *.webp)",
        )
        if path:
            copied = storage.copy_to_cache(path, "icons")
            if copied:
                self._icon_path = copied
                self._refresh_icon_preview()

    def _clear_icon(self) -> None:
        self._icon_path = None
        self._refresh_icon_preview()

    def _auto_fetch_icon(self) -> None:
        target = self.target_edit.text().strip()
        if not target:
            QMessageBox.information(self, "No target", "Please enter a URL or app path first.")
            return
        self.auto_btn.setEnabled(False)
        self.auto_btn.setText("Fetching…")
        link_type = self.type_combo.currentData()
        self._worker = _IconResolveWorker(target, link_type)
        self._worker.finished_ok.connect(self._on_icon_fetched)
        self._worker.failed.connect(self._on_icon_failed)
        self._worker.finished.connect(lambda: self.auto_btn.setEnabled(True) or self.auto_btn.setText("Auto-fetch"))
        self._worker.start()

    def _on_icon_fetched(self, path: str) -> None:
        self._icon_path = path
        self._refresh_icon_preview()

    def _on_icon_failed(self) -> None:
        QMessageBox.information(
            self, "Icon not found",
            "Could not auto-fetch an icon. You can pick one manually or leave it empty.",
        )

    def _refresh_icon_preview(self) -> None:
        if self._icon_path and os.path.exists(self._icon_path):
            pm = QPixmap(self._icon_path)
            if not pm.isNull():
                pm = pm.scaled(
                    ICON_SIZE - 12, ICON_SIZE - 12,
                    Qt.KeepAspectRatio, Qt.SmoothTransformation,
                )
                self.icon_preview.setPixmap(pm)
                return
        # Fallback: first letter
        text = (self.name_edit.text() or "?").strip()[:1].upper() or "?"
        self.icon_preview.setPixmap(QPixmap())
        self.icon_preview.setText(text)
        self.icon_preview.setStyleSheet(
            f"background-color: {COLORS['bg_input']}; border: 1px solid {COLORS['border']};"
            f"border-radius: 12px; color: {COLORS['accent']}; font-size: 22px; font-weight: 800;"
        )

    def _on_save(self) -> None:
        name = self.name_edit.text().strip()
        target = self.target_edit.text().strip()
        if not name:
            QMessageBox.warning(self, "Missing name", "Please enter a display name.")
            return
        if not target:
            QMessageBox.warning(self, "Missing target", "Please enter a URL or file path.")
            return

        link_type = self.type_combo.currentData()
        # Auto-normalize URLs
        if link_type == "url":
            target = utils.normalize_url(target)

        self.accept()
        self._result = {
            "id": self._original["id"] if self._is_edit else storage.new_id(),
            "name": name,
            "caption": self.caption_edit.text().strip(),
            "target": target,
            "type": link_type,
            "icon_path": self._icon_path,
        }

    def get_result(self) -> dict:
        return self._result


class GroupDialog(QDialog):
    """Add or edit a group: name + background (color or image)."""

    def __init__(self, group: Optional[dict] = None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Group" if group else "New Group")
        self.setModal(True)
        self.setMinimumWidth(560)
        self._background = (
            dict(group.get("background", {"type": "color", "value": "#1f2937"}))
            if group
            else {"type": "color", "value": "#1f2937"}
        )
        self._is_edit = group is not None
        self._original = group

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 26, 28, 24)
        root.setSpacing(18)

        # Header
        sub = QLabel("GROUP CONFIGURATION")
        sub.setObjectName("DialogSubtitle")
        title = QLabel("Edit Group" if group else "New Group")
        title.setObjectName("DialogTitle")
        root.addWidget(sub)
        root.addWidget(title)

        # Name field
        col_name = QVBoxLayout()
        col_name.setSpacing(6)
        col_name.addWidget(_field_label("GROUP NAME"))
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("e.g. Work, Personal, Media…")
        self.name_edit.setProperty("test_id", "group-name-input")
        if group:
            self.name_edit.setText(group.get("name", ""))
        col_name.addWidget(self.name_edit)
        root.addLayout(col_name)

        # Background section
        bg_label = _field_label("BACKGROUND — PRESETS")
        root.addWidget(bg_label)

        swatches_wrap = QGridLayout()
        swatches_wrap.setHorizontalSpacing(8)
        swatches_wrap.setVerticalSpacing(8)
        self._swatch_buttons: list[QPushButton] = []
        for i, (name, color) in enumerate(PRESET_BACKGROUNDS):
            btn = QPushButton()
            btn.setObjectName("ColorSwatch")
            btn.setToolTip(f"{name}  {color}")
            btn.setStyleSheet(
                f"QPushButton#ColorSwatch{{background-color:{color};}}"
                f"QPushButton#ColorSwatch[selected=\"true\"]{{border:3px solid {COLORS['accent']};}}"
            )
            btn.clicked.connect(lambda _=False, c=color: self._set_color(c))
            btn.setProperty("test_id", f"swatch-{color}")
            swatches_wrap.addWidget(btn, i // 10, i % 10)
            self._swatch_buttons.append(btn)
        root.addLayout(swatches_wrap)

        # Custom background image row
        img_row = QHBoxLayout()
        img_row.setSpacing(8)
        self.pick_bg_btn = QPushButton("Pick background image…")
        self.pick_bg_btn.setObjectName("GhostBtn")
        self.pick_bg_btn.clicked.connect(self._pick_bg_image)
        self.clear_bg_btn = QPushButton("Reset to color")
        self.clear_bg_btn.setObjectName("IconBtn")
        self.clear_bg_btn.clicked.connect(lambda: self._set_color("#1f2937"))
        self.bg_status = QLabel()
        self.bg_status.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 11px;")
        img_row.addWidget(self.pick_bg_btn)
        img_row.addWidget(self.clear_bg_btn)
        img_row.addStretch(1)
        img_row.addWidget(self.bg_status)
        root.addLayout(img_row)

        # Preview
        self.preview = QFrame()
        self.preview.setMinimumHeight(90)
        self.preview.setFrameShape(QFrame.NoFrame)
        self.preview.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        root.addWidget(self.preview)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)
        btn_row.addStretch(1)
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setObjectName("GhostBtn")
        self.cancel_btn.clicked.connect(self.reject)
        self.save_btn = QPushButton("Save Group")
        self.save_btn.setObjectName("PrimaryBtn")
        self.save_btn.clicked.connect(self._on_save)
        btn_row.addWidget(self.cancel_btn)
        btn_row.addWidget(self.save_btn)
        root.addLayout(btn_row)

        self._refresh_selection()
        self._refresh_preview()

    def _set_color(self, color: str) -> None:
        self._background = {"type": "color", "value": color}
        self._refresh_selection()
        self._refresh_preview()

    def _pick_bg_image(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Choose background image", "",
            "Images (*.png *.jpg *.jpeg *.bmp *.webp)",
        )
        if path:
            copied = storage.copy_to_cache(path, "backgrounds")
            if copied:
                self._background = {"type": "image", "value": copied}
                self._refresh_selection()
                self._refresh_preview()

    def _refresh_selection(self) -> None:
        current_color = (
            self._background.get("value") if self._background.get("type") == "color" else None
        )
        for btn, (_, color) in zip(self._swatch_buttons, PRESET_BACKGROUNDS):
            selected = (color == current_color)
            border = f"3px solid {COLORS['accent']}" if selected else f"2px solid {COLORS['border']}"
            btn.setStyleSheet(
                f"QPushButton#ColorSwatch{{background-color:{color};"
                f"border:{border}; border-radius:22px;"
                f"min-width:40px; min-height:40px; max-width:40px; max-height:40px;}}"
            )

    def _refresh_preview(self) -> None:
        if self._background.get("type") == "image":
            path = self._background["value"].replace("\\", "/")
            self.preview.setStyleSheet(
                f"QFrame{{border-radius:12px; background-image:url('{path}');"
                f"background-position:center; background-repeat:no-repeat;"
                f"border:1px solid {COLORS['border']};}}"
            )
            self.bg_status.setText("Custom image")
        else:
            color = self._background.get("value", "#1f2937")
            self.preview.setStyleSheet(
                f"QFrame{{border-radius:12px; background-color:{color}; border:1px solid {COLORS['border']};}}"
            )
            self.bg_status.setText(color.upper())

    def _on_save(self) -> None:
        name = self.name_edit.text().strip()
        if not name:
            QMessageBox.warning(self, "Missing name", "Please enter a group name.")
            return
        self.accept()
        self._result = {
            "id": self._original["id"] if self._is_edit else storage.new_id(),
            "name": name,
            "background": self._background,
            "links": self._original["links"] if self._is_edit else [],
        }

    def get_result(self) -> dict:
        return self._result
