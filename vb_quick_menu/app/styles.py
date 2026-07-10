"""Central QSS stylesheet + design tokens for VB Quick Menu.

Aesthetic direction: warm charcoal + amber accent (avoids AI-slop purple gradients).
"""

# --- Design tokens ---
COLORS = {
    "bg_deep": "#0f1216",
    "bg_panel": "#171b21",
    "bg_card": "#1f242c",
    "bg_card_hover": "#282e38",
    "bg_input": "#12161b",
    "border": "#2a313c",
    "border_strong": "#3a4250",
    "text_primary": "#e8e6df",
    "text_secondary": "#a29c8f",
    "text_muted": "#6f6a5f",
    "accent": "#d4a24c",         # warm amber
    "accent_hover": "#e6b45c",
    "accent_soft": "#3a2f1a",
    "danger": "#c44a4a",
    "danger_hover": "#d55a5a",
    "success": "#7aa676",
}

# Preset background colors offered when configuring a group.
PRESET_BACKGROUNDS = [
    ("Charcoal", "#1f2937"),
    ("Ink", "#0f172a"),
    ("Forest", "#1c2b24"),
    ("Wine", "#2b1720"),
    ("Ocean", "#122a3a"),
    ("Sand", "#2a231a"),
    ("Slate", "#232830"),
    ("Plum", "#241a2b"),
    ("Rust", "#2b1e17"),
    ("Moss", "#1e2418"),
]


STYLESHEET = f"""
* {{
    font-family: "Segoe UI", "Tahoma", "Cairo", "Arial", sans-serif;
    color: {COLORS['text_primary']};
}}

QMainWindow, QDialog, QWidget#RootPanel {{
    background-color: {COLORS['bg_deep']};
}}

/* ============ TOP BAR ============ */
QWidget#TopBar {{
    background-color: {COLORS['bg_panel']};
    border-bottom: 1px solid {COLORS['border']};
}}

QLabel#AppTitle {{
    color: {COLORS['text_primary']};
    font-size: 15px;
    font-weight: 700;
    letter-spacing: 0.5px;
}}

QLabel#AppSubtitle {{
    color: {COLORS['text_muted']};
    font-size: 10px;
    letter-spacing: 3px;
    text-transform: uppercase;
}}

/* ============ GROUP TABS (top strip) ============ */
QScrollArea#GroupStrip {{
    background: transparent;
    border: none;
}}
QScrollArea#GroupStrip QWidget {{ background: transparent; }}

QPushButton#GroupTab {{
    background-color: transparent;
    color: {COLORS['text_secondary']};
    border: 1px solid transparent;
    border-radius: 18px;
    padding: 6px 16px;
    font-size: 12px;
    font-weight: 600;
}}
QPushButton#GroupTab:hover {{
    color: {COLORS['text_primary']};
    background-color: {COLORS['bg_card']};
}}
QPushButton#GroupTab[active="true"] {{
    color: {COLORS['bg_deep']};
    background-color: {COLORS['accent']};
    border: 1px solid {COLORS['accent']};
}}
QPushButton#GroupTab[active="true"]:hover {{
    background-color: {COLORS['accent_hover']};
}}

QPushButton#AddGroupBtn {{
    background-color: transparent;
    color: {COLORS['accent']};
    border: 1px dashed {COLORS['border_strong']};
    border-radius: 18px;
    padding: 6px 14px;
    font-weight: 700;
    font-size: 12px;
}}
QPushButton#AddGroupBtn:hover {{
    border-color: {COLORS['accent']};
    background-color: {COLORS['accent_soft']};
}}

/* ============ GROUP PAGE ============ */
QWidget#GroupPage {{
    background-color: {COLORS['bg_deep']};
}}

QLabel#GroupHeader {{
    color: {COLORS['text_primary']};
    font-size: 26px;
    font-weight: 800;
    letter-spacing: -0.5px;
}}

QLabel#GroupMeta {{
    color: {COLORS['text_muted']};
    font-size: 11px;
    letter-spacing: 2px;
    text-transform: uppercase;
}}

/* ============ LINK CARDS ============ */
QPushButton#LinkCard {{
    background-color: rgba(23, 27, 33, 220);
    border: 1px solid {COLORS['border']};
    border-radius: 14px;
    padding: 14px;
    text-align: left;
    color: {COLORS['text_primary']};
}}
QPushButton#LinkCard:hover {{
    background-color: rgba(40, 46, 56, 230);
    border-color: {COLORS['accent']};
}}

QLabel#LinkName {{
    color: {COLORS['text_primary']};
    font-size: 13px;
    font-weight: 700;
}}
QLabel#LinkCaption {{
    color: {COLORS['text_secondary']};
    font-size: 10px;
}}

QPushButton#EmptyAddBtn {{
    background-color: transparent;
    color: {COLORS['accent']};
    border: 2px dashed {COLORS['border_strong']};
    border-radius: 16px;
    padding: 40px;
    font-size: 13px;
    font-weight: 600;
}}
QPushButton#EmptyAddBtn:hover {{
    border-color: {COLORS['accent']};
    background-color: {COLORS['accent_soft']};
}}

/* ============ ACTION BUTTONS ============ */
QPushButton#PrimaryBtn {{
    background-color: {COLORS['accent']};
    color: {COLORS['bg_deep']};
    border: none;
    border-radius: 10px;
    padding: 10px 22px;
    font-weight: 700;
    font-size: 12px;
    letter-spacing: 0.4px;
}}
QPushButton#PrimaryBtn:hover {{
    background-color: {COLORS['accent_hover']};
}}
QPushButton#PrimaryBtn:disabled {{
    background-color: {COLORS['border']};
    color: {COLORS['text_muted']};
}}

QPushButton#GhostBtn {{
    background-color: transparent;
    color: {COLORS['text_secondary']};
    border: 1px solid {COLORS['border_strong']};
    border-radius: 10px;
    padding: 9px 18px;
    font-weight: 600;
    font-size: 12px;
}}
QPushButton#GhostBtn:hover {{
    color: {COLORS['text_primary']};
    border-color: {COLORS['text_secondary']};
    background-color: {COLORS['bg_card']};
}}

QPushButton#DangerBtn {{
    background-color: transparent;
    color: {COLORS['danger']};
    border: 1px solid {COLORS['danger']};
    border-radius: 10px;
    padding: 9px 18px;
    font-weight: 600;
    font-size: 12px;
}}
QPushButton#DangerBtn:hover {{
    background-color: {COLORS['danger']};
    color: {COLORS['text_primary']};
}}

QPushButton#IconBtn {{
    background: transparent;
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    padding: 6px 10px;
    color: {COLORS['text_secondary']};
    font-size: 11px;
}}
QPushButton#IconBtn:hover {{
    color: {COLORS['accent']};
    border-color: {COLORS['accent']};
}}

/* ============ INPUTS ============ */
QLineEdit, QTextEdit, QComboBox {{
    background-color: {COLORS['bg_input']};
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    padding: 8px 12px;
    color: {COLORS['text_primary']};
    font-size: 12px;
    selection-background-color: {COLORS['accent']};
    selection-color: {COLORS['bg_deep']};
}}
QLineEdit:focus, QTextEdit:focus, QComboBox:focus {{
    border-color: {COLORS['accent']};
}}
QComboBox::drop-down {{
    border: none;
    width: 20px;
}}
QComboBox QAbstractItemView {{
    background-color: {COLORS['bg_panel']};
    border: 1px solid {COLORS['border']};
    color: {COLORS['text_primary']};
    selection-background-color: {COLORS['accent_soft']};
    selection-color: {COLORS['text_primary']};
    outline: 0;
}}

QLabel#FieldLabel {{
    color: {COLORS['text_secondary']};
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 1.5px;
    text-transform: uppercase;
}}

QLabel#DialogTitle {{
    color: {COLORS['text_primary']};
    font-size: 20px;
    font-weight: 800;
    letter-spacing: -0.3px;
}}
QLabel#DialogSubtitle {{
    color: {COLORS['text_muted']};
    font-size: 11px;
    letter-spacing: 2px;
    text-transform: uppercase;
}}

/* ============ SCROLLBARS ============ */
QScrollBar:vertical {{
    background: transparent;
    width: 10px;
    margin: 4px 2px;
}}
QScrollBar::handle:vertical {{
    background: {COLORS['border_strong']};
    border-radius: 4px;
    min-height: 30px;
}}
QScrollBar::handle:vertical:hover {{
    background: {COLORS['accent']};
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
    background: transparent;
    border: none;
    height: 0;
}}

QScrollBar:horizontal {{
    background: transparent;
    height: 8px;
    margin: 2px 4px;
}}
QScrollBar::handle:horizontal {{
    background: {COLORS['border_strong']};
    border-radius: 3px;
    min-width: 30px;
}}
QScrollBar::handle:horizontal:hover {{
    background: {COLORS['accent']};
}}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal,
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{
    background: transparent;
    border: none;
    width: 0;
}}

/* ============ MENU ============ */
QMenu {{
    background-color: {COLORS['bg_panel']};
    border: 1px solid {COLORS['border']};
    color: {COLORS['text_primary']};
    padding: 6px;
    border-radius: 8px;
}}
QMenu::item {{
    padding: 8px 24px;
    border-radius: 6px;
    font-size: 12px;
}}
QMenu::item:selected {{
    background-color: {COLORS['accent_soft']};
    color: {COLORS['accent']};
}}
QMenu::separator {{
    height: 1px;
    background: {COLORS['border']};
    margin: 4px 8px;
}}

/* ============ MESSAGE BOX ============ */
QMessageBox {{
    background-color: {COLORS['bg_panel']};
}}
QMessageBox QPushButton {{
    background-color: {COLORS['bg_card']};
    color: {COLORS['text_primary']};
    border: 1px solid {COLORS['border_strong']};
    border-radius: 6px;
    padding: 6px 18px;
    min-width: 70px;
    font-weight: 600;
}}
QMessageBox QPushButton:hover {{
    background-color: {COLORS['bg_card_hover']};
    border-color: {COLORS['accent']};
}}

/* ============ COLOR SWATCHES ============ */
QPushButton#ColorSwatch {{
    border: 2px solid {COLORS['border']};
    border-radius: 22px;
    min-width: 40px;
    min-height: 40px;
    max-width: 40px;
    max-height: 40px;
}}
QPushButton#ColorSwatch[selected="true"] {{
    border: 3px solid {COLORS['accent']};
}}
"""
