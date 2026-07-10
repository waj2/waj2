"""Main window: top bar with app title + group tabs, and the group page below."""
from __future__ import annotations

from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QMessageBox,
    QFrame,
    QSizePolicy,
)

from . import storage
from .dialogs import LinkDialog, GroupDialog
from .group_page import GroupPage
from .styles import STYLESHEET, COLORS


class MainWindow(QMainWindow):
    """Top-level window."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("VB Quick Menu")
        self.resize(1200, 780)
        self.setMinimumSize(880, 560)
        self.setStyleSheet(STYLESHEET)

        self.data = storage.load_data()

        root = QWidget()
        root.setObjectName("RootPanel")
        self.setCentralWidget(root)

        outer = QVBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        outer.addWidget(self._build_top_bar())
        outer.addWidget(self._build_group_strip())

        self.group_page = GroupPage()
        self.group_page.add_link_requested.connect(self._add_link)
        self.group_page.edit_link_requested.connect(self._edit_link)
        self.group_page.delete_link_requested.connect(self._delete_link)
        self.group_page.edit_group_requested.connect(self._edit_group)
        self.group_page.delete_group_requested.connect(self._delete_group)
        outer.addWidget(self.group_page, 1)

        self._refresh_group_strip()
        self._refresh_group_page()

    # ---------- UI builders ----------
    def _build_top_bar(self) -> QWidget:
        bar = QWidget()
        bar.setObjectName("TopBar")
        bar.setFixedHeight(64)

        row = QHBoxLayout(bar)
        row.setContentsMargins(28, 8, 28, 8)
        row.setSpacing(18)

        # Title block
        col = QVBoxLayout()
        col.setSpacing(0)
        sub = QLabel("SPEED DIAL  //  WIN 10 · 11")
        sub.setObjectName("AppSubtitle")
        title = QLabel("VB Quick Menu")
        title.setObjectName("AppTitle")
        col.addWidget(sub)
        col.addWidget(title)
        row.addLayout(col)

        row.addStretch(1)

        return bar

    def _build_group_strip(self) -> QWidget:
        wrapper = QWidget()
        wrapper.setStyleSheet(f"background-color: {COLORS['bg_panel']};"
                              f"border-bottom: 1px solid {COLORS['border']};")
        wrapper.setFixedHeight(58)

        strip_layout = QHBoxLayout(wrapper)
        strip_layout.setContentsMargins(20, 10, 20, 10)
        strip_layout.setSpacing(10)

        self.group_strip_scroll = QScrollArea()
        self.group_strip_scroll.setObjectName("GroupStrip")
        self.group_strip_scroll.setWidgetResizable(True)
        self.group_strip_scroll.setFrameShape(QFrame.NoFrame)
        self.group_strip_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.group_strip_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        self.group_strip_host = QWidget()
        self.group_strip_layout = QHBoxLayout(self.group_strip_host)
        self.group_strip_layout.setContentsMargins(0, 0, 0, 0)
        self.group_strip_layout.setSpacing(8)
        self.group_strip_layout.setAlignment(Qt.AlignLeft)
        self.group_strip_scroll.setWidget(self.group_strip_host)
        strip_layout.addWidget(self.group_strip_scroll, 1)

        self.add_group_btn = QPushButton("＋  New Group")
        self.add_group_btn.setObjectName("AddGroupBtn")
        self.add_group_btn.setCursor(Qt.PointingHandCursor)
        self.add_group_btn.setProperty("test_id", "add-group-btn")
        self.add_group_btn.clicked.connect(self._add_group)
        strip_layout.addWidget(self.add_group_btn)

        return wrapper

    # ---------- data helpers ----------
    def _active_group(self) -> Optional[dict]:
        aid = self.data.get("active_group_id")
        for g in self.data["groups"]:
            if g["id"] == aid:
                return g
        return self.data["groups"][0] if self.data["groups"] else None

    def _set_active_group(self, group_id: str) -> None:
        self.data["active_group_id"] = group_id
        storage.save_data(self.data)
        self._refresh_group_strip()
        self._refresh_group_page()

    def _persist(self) -> None:
        storage.save_data(self.data)

    # ---------- refresh ----------
    def _refresh_group_strip(self) -> None:
        # Clear
        while self.group_strip_layout.count():
            item = self.group_strip_layout.takeAt(0)
            w = item.widget()
            if w:
                w.setParent(None)
                w.deleteLater()

        active = self._active_group()
        active_id = active["id"] if active else None

        for group in self.data["groups"]:
            btn = QPushButton(group["name"])
            btn.setObjectName("GroupTab")
            btn.setCursor(Qt.PointingHandCursor)
            is_active = group["id"] == active_id
            btn.setProperty("test_id", f"group-tab-{group['id']}")
            if is_active:
                btn.setStyleSheet(
                    f"QPushButton#GroupTab{{"
                    f"background-color:{COLORS['accent']};"
                    f"color:{COLORS['bg_deep']};"
                    f"border:1px solid {COLORS['accent']};"
                    f"border-radius:18px; padding:6px 16px;"
                    f"font-size:12px; font-weight:700;}}"
                    f"QPushButton#GroupTab:hover{{background-color:{COLORS['accent_hover']};}}"
                )
            btn.clicked.connect(lambda _=False, gid=group["id"]: self._set_active_group(gid))
            self.group_strip_layout.addWidget(btn)

        self.group_strip_layout.addStretch(1)

    def _refresh_group_page(self) -> None:
        self.group_page.set_group(self._active_group())

    # ---------- actions: groups ----------
    def _add_group(self) -> None:
        dlg = GroupDialog(parent=self)
        if dlg.exec() == GroupDialog.Accepted:
            new_group = dlg.get_result()
            self.data["groups"].append(new_group)
            self.data["active_group_id"] = new_group["id"]
            self._persist()
            self._refresh_group_strip()
            self._refresh_group_page()

    def _edit_group(self) -> None:
        active = self._active_group()
        if not active:
            return
        dlg = GroupDialog(group=active, parent=self)
        if dlg.exec() == GroupDialog.Accepted:
            updated = dlg.get_result()
            for i, g in enumerate(self.data["groups"]):
                if g["id"] == active["id"]:
                    self.data["groups"][i] = updated
                    break
            self._persist()
            self._refresh_group_strip()
            self._refresh_group_page()

    def _delete_group(self) -> None:
        active = self._active_group()
        if not active:
            return
        if active.get("links"):
            QMessageBox.warning(
                self, "Group is not empty",
                "This group still has links.\nRemove all links first, then delete the group.",
            )
            return
        confirm = QMessageBox.question(
            self, "Delete group",
            f"Delete the group '{active['name']}'?  This can't be undone.",
        )
        if confirm != QMessageBox.Yes:
            return
        self.data["groups"] = [g for g in self.data["groups"] if g["id"] != active["id"]]
        self.data["active_group_id"] = (
            self.data["groups"][0]["id"] if self.data["groups"] else None
        )
        self._persist()
        self._refresh_group_strip()
        self._refresh_group_page()

    # ---------- actions: links ----------
    def _add_link(self) -> None:
        active = self._active_group()
        if not active:
            return
        dlg = LinkDialog(parent=self)
        if dlg.exec() == LinkDialog.Accepted:
            link = dlg.get_result()
            active["links"].append(link)
            self._persist()
            self._refresh_group_page()

    def _edit_link(self, link_id: str) -> None:
        active = self._active_group()
        if not active:
            return
        for i, link in enumerate(active["links"]):
            if link["id"] == link_id:
                dlg = LinkDialog(link=link, parent=self)
                if dlg.exec() == LinkDialog.Accepted:
                    active["links"][i] = dlg.get_result()
                    self._persist()
                    self._refresh_group_page()
                return

    def _delete_link(self, link_id: str) -> None:
        active = self._active_group()
        if not active:
            return
        link = next((lnk for lnk in active["links"] if lnk["id"] == link_id), None)
        if not link:
            return
        confirm = QMessageBox.question(
            self, "Delete link",
            f"Delete link '{link['name']}'?",
        )
        if confirm != QMessageBox.Yes:
            return
        active["links"] = [lnk for lnk in active["links"] if lnk["id"] != link_id]
        self._persist()
        self._refresh_group_page()
