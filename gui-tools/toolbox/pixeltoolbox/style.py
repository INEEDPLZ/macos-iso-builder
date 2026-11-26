"""Shared PixelParrot look for the Toolbox and Welcome apps (PyQt6)."""
from __future__ import annotations

import os

from PyQt6.QtGui import QColor, QFont, QFontDatabase, QPalette

ORANGE = "#FF8200"
ORANGE_DARK = "#B35B00"
ORANGE_LIGHT = "#FFB15C"
BLACK = "#0B0B0B"
PANEL = "#151311"
SURFACE = "#1E1B18"
GREY = "#4A4540"
GREY_LIGHT = "#8C847C"
CREAM = "#F4EBDD"
RED = "#E5483E"
GREEN = "#4CC35A"

FONT_FAMILY = "Departure Mono"
_FONT_PATHS = [
    "/usr/share/fonts/opentype/pixelparrot/DepartureMono-Regular.otf",
    os.path.join(os.path.dirname(__file__), "..", "..", "..", "theme", "fonts",
                 "DepartureMono-Regular.otf"),
]

QSS = f"""
* {{ font-family: "{FONT_FAMILY}", monospace; font-size: 11px; }}
QWidget {{ background: {SURFACE}; color: {CREAM}; }}
QMainWindow, QDialog {{ background: {SURFACE}; }}
QLabel#Title {{ font-size: 22px; color: {ORANGE}; }}
QLabel#Subtle {{ color: {GREY_LIGHT}; }}
QLabel#Error {{ color: {RED}; }}
QLabel#Banner {{ background: {ORANGE}; color: {BLACK}; padding: 6px; }}
QLabel#Warn {{ background: #3A2A12; color: {ORANGE_LIGHT}; border: 2px solid {ORANGE_DARK}; padding: 6px; }}
QLineEdit, QPlainTextEdit, QTextEdit, QComboBox, QSpinBox {{
    background: {PANEL}; border: 2px solid {GREY}; padding: 4px; border-radius: 0;
    selection-background-color: {ORANGE}; selection-color: {BLACK};
}}
QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus {{ border-color: {ORANGE}; }}
QPlainTextEdit#Command {{ color: {ORANGE_LIGHT}; border-color: {ORANGE_DARK}; }}
QPlainTextEdit#Output {{ background: {BLACK}; }}
QPushButton {{
    background: {PANEL}; border: 2px solid {GREY}; padding: 6px 12px; border-radius: 0;
}}
QPushButton:hover {{ border-color: {ORANGE}; }}
QPushButton:pressed {{ background: {ORANGE_DARK}; }}
QPushButton:disabled {{ color: {GREY}; border-color: {PANEL}; }}
QPushButton#Primary {{ background: {ORANGE}; color: {BLACK}; border-color: {ORANGE}; }}
QPushButton#Primary:disabled {{ background: {GREY}; border-color: {GREY}; color: {PANEL}; }}
QPushButton#Danger {{ border-color: {RED}; color: {RED}; }}
QPushButton#Danger:disabled {{ border-color: {PANEL}; color: {GREY}; }}
QListWidget {{ background: {PANEL}; border: 2px solid {GREY}; outline: 0; }}
QListWidget::item {{ padding: 6px; }}
QListWidget::item:selected {{ background: {ORANGE}; color: {BLACK}; }}
QListWidget::item:hover:!selected {{ background: #2A2622; }}
QCheckBox::indicator {{ width: 12px; height: 12px; border: 2px solid {GREY}; background: {PANEL}; }}
QCheckBox::indicator:checked {{ background: {ORANGE}; border-color: {ORANGE}; }}
QComboBox QAbstractItemView {{ background: {PANEL}; selection-background-color: {ORANGE};
    selection-color: {BLACK}; border: 2px solid {ORANGE}; }}
QToolBar {{ background: {PANEL}; border: 0; border-bottom: 2px solid {ORANGE}; spacing: 6px; padding: 4px; }}
QScrollBar:vertical {{ background: {PANEL}; width: 10px; }}
QScrollBar::handle:vertical {{ background: {GREY}; min-height: 20px; }}
QScrollBar::handle:vertical:hover {{ background: {ORANGE}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; width: 0; }}
QScrollBar:horizontal {{ background: {PANEL}; height: 10px; }}
QScrollBar::handle:horizontal {{ background: {GREY}; min-width: 20px; }}
QSplitter::handle {{ background: {GREY}; }}
QMenuBar {{ background: {PANEL}; }}
QMenuBar::item:selected, QMenu::item:selected {{ background: {ORANGE}; color: {BLACK}; }}
QMenu {{ background: {PANEL}; border: 2px solid {ORANGE}; }}
QToolTip {{ background: {BLACK}; color: {CREAM}; border: 2px solid {ORANGE}; }}
QGroupBox {{ border: 2px solid {GREY}; margin-top: 14px; padding-top: 8px; }}
QGroupBox::title {{ subcontrol-origin: margin; left: 8px; color: {ORANGE}; }}
"""


def apply(app) -> None:
    for path in _FONT_PATHS:
        if os.path.exists(path):
            QFontDatabase.addApplicationFont(os.path.abspath(path))
            break
    font = QFont(FONT_FAMILY)
    font.setPixelSize(11)
    font.setStyleStrategy(QFont.StyleStrategy.NoAntialias)
    app.setFont(font)
    pal = QPalette()
    for role, color in (
        (QPalette.ColorRole.Window, SURFACE), (QPalette.ColorRole.WindowText, CREAM),
        (QPalette.ColorRole.Base, PANEL), (QPalette.ColorRole.Text, CREAM),
        (QPalette.ColorRole.Button, PANEL), (QPalette.ColorRole.ButtonText, CREAM),
        (QPalette.ColorRole.Highlight, ORANGE), (QPalette.ColorRole.HighlightedText, BLACK),
        (QPalette.ColorRole.ToolTipBase, BLACK), (QPalette.ColorRole.ToolTipText, CREAM),
        (QPalette.ColorRole.PlaceholderText, GREY_LIGHT), (QPalette.ColorRole.Link, ORANGE_LIGHT),
    ):
        pal.setColor(role, QColor(color))
    app.setPalette(pal)
    app.setStyleSheet(QSS)
