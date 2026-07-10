"""Group page: shows a grid of link cards for the selected group.

Provides scroll-up/scroll-down buttons for quick navigation as required.
"""
from __future__ import annotations

import os
import subprocess
import sys
import webbrowser
from typing import Callable, Optional

from PySide6.QtCore import Qt, QSize, Signal
from PySide6.QtGui import QPixmap, QIcon, QAction, QCursor
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QGridLayout,
    QMenu,
    QMessageBox,
    QSizePolicy,
    QFrame,
)

from .styles import COLORS


CARD_MIN_WIDTH = 190
CARD_HEIGHT = 96
ICON_BOX = 46


def _launch_target(target: str, link_type: str) -> tuple[bool, str]:
    """Open a URL in default browser or launch an app/file."""
    try:
        if link_type == "url" or target.lower().startswith(("http://", "https://")):
            webbrowser.open(target)
            return True, ""
        # Application / file
        if not os.path.exists(target):
            return False, f"Path not found:\n{target}"
        if sys.platform.startswith("win"):
            os.startfile(target)  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.Popen(["open", target])
        else:
            subprocess.Popen(["xdg-open", target])
        return True, ""
    except Exception as e:  # pragma: no cover - defensive
        return False, str(e)


class LinkCard(QPushButton):
    """A single link card. Left-click launches; right-click shows menu."""

    edit_requested = Signal(str)
    delete_requested = Signal(str)

    def __init__(self, link: dict, parent=None):
        super().__init__(parent)
        self.setObjectName("LinkCard")
        self.link = link
        self.setMinimumWidth(CARD_MIN_WIDTH)
        self.setFixedHeight(CARD_HEIGHT)
        self.setCursor(Qt.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setProperty("test_id", f"link-card-{link['id']}")

        row = QHBoxLayout(self)
        row.setContentsMargins(12, 12, 12, 12)
        row.setSpacing(12)

        self.icon_lbl = QLabel()
        self.icon_lbl.setFixedSize(ICON_BOX, ICON_BOX)
        self.icon_lbl.setAlignment(Qt.AlignCenter)
        self._paint_icon()
        row.addWidget(self.icon_lbl)

        text_col = QVBoxLayout()
        text_col.setSpacing(2)
        name_lbl = QLabel(link.get("name", "Untitled"))
        name_lbl.setObjectName("LinkName")
        name_lbl.setWordWrap(False)
        cap = (link.get("caption") or "").strip()
        cap_lbl = QLabel(cap or self._short_target())
        cap_lbl.setObjectName("LinkCaption")
        cap_lbl.setWordWrap(False)
        text_col.addWidget(name_lbl)
        text_col.addWidget(cap_lbl)
        text_col.addStretch(1)
        row.addLayout(text_col, 1)

        self.clicked.connect(self._on_click)
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self._show_menu)

    def _short_target(self) -> str:
        t = self.link.get("target", "")
        if len(t) > 42:
            return t[:39] + "…"
        return t

    def _paint_icon(self) -> None:
        icon_path = self.link.get("icon_path")
        if icon_path and os.path.exists(icon_path):
            pm = QPixmap(icon_path)
            if not pm.isNull():
                pm = pm.scaled(
                    ICON_BOX - 6, ICON_BOX - 6,
                    Qt.KeepAspectRatio, Qt.SmoothTransformation,
                )
                self.icon_lbl.setPixmap(pm)
                self.icon_lbl.setStyleSheet(
                    f"background-color: {COLORS['bg_input']}; border-radius: 10px;"
                )
                return
        # Fallback letter tile
        letter = (self.link.get("name") or "?").strip()[:1].upper() or "?"
        self.icon_lbl.setText(letter)
        self.icon_lbl.setStyleSheet(
            f"background-color: {COLORS['accent_soft']}; color: {COLORS['accent']};"
            f"border-radius: 10px; font-size: 20px; font-weight: 800;"
        )

    def _on_click(self) -> None:
        ok, err = _launch_target(self.link.get("target", ""), self.link.get("type", "url"))
        if not ok:
            QMessageBox.warning(self, "Could not open", err or "Unknown error.")

    def _show_menu(self, pos) -> None:
        menu = QMenu(self)
        act_open = QAction("Open", self)
        act_open.triggered.connect(self._on_click)
        act_edit = QAction("Edit link…", self)
        act_edit.triggered.connect(lambda: self.edit_requested.emit(self.link["id"]))
        act_del = QAction("Delete link", self)
        act_del.triggered.connect(lambda: self.delete_requested.emit(self.link["id"]))
        menu.addAction(act_open)
        menu.addSeparator()
        menu.addAction(act_edit)
        menu.addAction(act_del)
        menu.exec(self.mapToGlobal(pos))


class GroupPage(QWidget):
    """The page shown for a group: header + link grid with scroll controls."""

    add_link_requested = Signal()
    edit_link_requested = Signal(str)
    delete_link_requested = Signal(str)
    edit_group_requested = Signal()
    delete_group_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("GroupPage")
        self._group: Optional[dict] = None

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # Background frame that we can restyle per group
        self.bg_frame = QFrame()
        self.bg_frame.setObjectName("GroupBgFrame")
        outer.addWidget(self.bg_frame, 1)

        content = QVBoxLayout(self.bg_frame)
        content.setContentsMargins(40, 28, 40, 20)
        content.setSpacing(18)

        # Header row
        header_row = QHBoxLayout()
        header_row.setSpacing(14)
        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        self.meta_lbl = QLabel("GROUP")
        self.meta_lbl.setObjectName("GroupMeta")
        self.title_lbl = QLabel("—")
        self.title_lbl.setObjectName("GroupHeader")
        title_col.addWidget(self.meta_lbl)
        title_col.addWidget(self.title_lbl)
        header_row.addLayout(title_col, 1)

        # Scroll buttons
        self.up_btn = QPushButton("▲")
        self.up_btn.setObjectName("IconBtn")
        self.up_btn.setFixedSize(38, 38)
        self.up_btn.setToolTip("Scroll up")
        self.up_btn.setProperty("test_id", "scroll-up-btn")
        self.up_btn.clicked.connect(self._scroll_up)

        self.down_btn = QPushButton("▼")
        self.down_btn.setObjectName("IconBtn")
        self.down_btn.setFixedSize(38, 38)
        self.down_btn.setToolTip("Scroll down")
        self.down_btn.setProperty("test_id", "scroll-down-btn")
        self.down_btn.clicked.connect(self._scroll_down)

        header_row.addWidget(self.up_btn)
        header_row.addWidget(self.down_btn)

        self.edit_group_btn = QPushButton("Group settings")
        self.edit_group_btn.setObjectName("GhostBtn")
        self.edit_group_btn.setProperty("test_id", "edit-group-btn")
        self.edit_group_btn.clicked.connect(self.edit_group_requested.emit)
        header_row.addWidget(self.edit_group_btn)

        self.delete_group_btn = QPushButton("Delete group")
        self.delete_group_btn.setObjectName("DangerBtn")
        self.delete_group_btn.setProperty("test_id", "delete-group-btn")
        self.delete_group_btn.clicked.connect(self.delete_group_requested.emit)
        header_row.addWidget(self.delete_group_btn)

        self.add_link_btn = QPushButton("+  Add Link")
        self.add_link_btn.setObjectName("PrimaryBtn")
        self.add_link_btn.setProperty("test_id", "add-link-btn")
        self.add_link_btn.clicked.connect(self.add_link_requested.emit)
        header_row.addWidget(self.add_link_btn)

        content.addLayout(header_row)

        # Scroll area with grid
        self.scroll = QScrollArea()
        self.scroll.setObjectName("LinkScroll")
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)
        self.scroll.setStyleSheet("QScrollArea{background:transparent;}"
                                  "QScrollArea > QWidget > QWidget{background:transparent;}")

        self.grid_host = QWidget()
        self.grid_host.setStyleSheet("background: transparent;")
        self.grid = QGridLayout(self.grid_host)
        self.grid.setContentsMargins(0, 4, 0, 30)
        self.grid.setHorizontalSpacing(14)
        self.grid.setVerticalSpacing(14)
        self.grid.setAlignment(Qt.AlignTop)
        self.scroll.setWidget(self.grid_host)
        content.addWidget(self.scroll, 1)

    def _scroll_up(self) -> None:
        bar = self.scroll.verticalScrollBar()
        bar.setValue(max(0, bar.value() - 240))

    def _scroll_down(self) -> None:
        bar = self.scroll.verticalScrollBar()
        bar.setValue(min(bar.maximum(), bar.value() + 240))

    def set_group(self, group: Optional[dict]) -> None:
        self._group = group
        # Clear grid: unparent immediately so old widgets are removed from view.
        while self.grid.count():
            item = self.grid.takeAt(0)
            w = item.widget()
            if w:
                w.setParent(None)
                w.deleteLater()

        if group is None:
            self.title_lbl.setText("No groups yet")
            self.meta_lbl.setText("GET STARTED")
            self._apply_background({"type": "color", "value": "#171b21"})
            self.edit_group_btn.setEnabled(False)
            self.delete_group_btn.setEnabled(False)
            self.add_link_btn.setEnabled(False)
            self.up_btn.setEnabled(False)
            self.down_btn.setEnabled(False)
            # Show a hint card
            hint = QLabel("Click  +  New Group  in the top bar to create your first group.")
            hint.setStyleSheet(
                f"color:{COLORS['text_muted']};font-size:13px;padding:32px;"
                f"border:2px dashed {COLORS['border_strong']}; border-radius:14px;"
            )
            hint.setAlignment(Qt.AlignCenter)
            self.grid.addWidget(hint, 0, 0, 1, 4)
            return

        self.edit_group_btn.setEnabled(True)
        self.delete_group_btn.setEnabled(True)
        self.add_link_btn.setEnabled(True)
        self.up_btn.setEnabled(True)
        self.down_btn.setEnabled(True)

        link_count = len(group.get("links", []))
        self.title_lbl.setText(group.get("name", "Untitled"))
        self.meta_lbl.setText(f"{link_count} LINK{'S' if link_count != 1 else ''}")
        self._apply_background(group.get("background") or {"type": "color", "value": "#1f2937"})

        links = group.get("links", [])
        if not links:
            empty_btn = QPushButton("＋  Add your first link to this group")
            empty_btn.setObjectName("EmptyAddBtn")
            empty_btn.setProperty("test_id", "empty-add-link-btn")
            empty_btn.setCursor(Qt.PointingHandCursor)
            empty_btn.clicked.connect(self.add_link_requested.emit)
            self.grid.addWidget(empty_btn, 0, 0, 1, 4)
            return

        cols = 4
        for i, link in enumerate(links):
            card = LinkCard(link, self.grid_host)
            card.edit_requested.connect(self.edit_link_requested.emit)
            card.delete_requested.connect(self.delete_link_requested.emit)
            self.grid.addWidget(card, i // cols, i % cols)

        # Make columns stretch evenly
        for c in range(cols):
            self.grid.setColumnStretch(c, 1)

    def _apply_background(self, background: dict) -> None:
        btype = background.get("type", "color")
        value = background.get("value", "#1f2937")
        if btype == "image" and os.path.exists(value):
            css_path = value.replace("\\", "/")
            self.bg_frame.setStyleSheet(
                f"QFrame#GroupBgFrame{{background-image:url('{css_path}');"
                f"background-position:center; background-repeat:no-repeat;}}"
            )
        else:
            self.bg_frame.setStyleSheet(
                f"QFrame#GroupBgFrame{{background-color:{value};}}"
            )
