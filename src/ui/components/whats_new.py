"""What's New card, in-overlay backdrop, and modal dialog."""

import json
import os
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QCursor
from PyQt6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from core.resources import resource_path
from ui.components.skeleton import clear_layout
from ui.styles import FONTS, THEMES


def load_changelog_entry(version: str, lang: str = "en"):
    """Loads localized changelog entry for *version* from assets/changelog.json."""
    path = resource_path("assets", "changelog.json")
    if not os.path.exists(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        return None

    ver_key = str(version or "").strip().lstrip("vV")
    ver_data = data.get(ver_key)
    if not isinstance(ver_data, dict):
        return None

    lang_key = str(lang or "en").lower().strip()
    entry = ver_data.get(lang_key) or ver_data.get("en")
    if not isinstance(entry, dict):
        return None
    return entry


class WhatsNewCard(QFrame):
    """Themed card displaying post-update highlights."""

    dismissed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("whats_new_card")
        self.setMaximumWidth(500)
        self.setMinimumWidth(420)
        self._theme_name = "gold"
        self._font_key = "standard"
        self._version = ""
        self._entry = None
        self._build_ui()
        self.apply_theme("gold", "standard")

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(12)

        # Top row: version badge + close button
        top_row = QHBoxLayout()
        top_row.setContentsMargins(0, 0, 0, 0)

        self.version_badge = QLabel("")
        self.version_badge.setObjectName("wn_version_badge")
        top_row.addWidget(self.version_badge)
        top_row.addStretch()

        self.btn_close = QPushButton("×")
        self.btn_close.setObjectName("wn_close_btn")
        self.btn_close.setFixedSize(28, 28)
        self.btn_close.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.btn_close.clicked.connect(self.dismissed.emit)
        top_row.addWidget(self.btn_close)
        root.addLayout(top_row)

        # Title & subtitle
        self.title_lbl = QLabel("")
        self.title_lbl.setObjectName("wn_title")
        self.title_lbl.setWordWrap(True)
        root.addWidget(self.title_lbl)

        self.subtitle_lbl = QLabel("")
        self.subtitle_lbl.setObjectName("wn_subtitle")
        self.subtitle_lbl.setWordWrap(True)
        root.addWidget(self.subtitle_lbl)

        # Divider
        self.divider = QFrame()
        self.divider.setFixedHeight(1)
        self.divider.setStyleSheet("background-color: rgba(148, 163, 184, 0.16);")
        root.addWidget(self.divider)

        # Scrollable items area
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll.setStyleSheet(
            "QScrollArea { background: transparent; border: none; }"
            "QScrollArea > QWidget > QWidget { background: transparent; }"
            "QScrollBar:vertical { background: transparent; width: 6px; margin: 2px 0; }"
            "QScrollBar::handle:vertical { background: rgba(148, 163, 184, 0.35); border-radius: 3px; min-height: 24px; }"
            "QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }"
        )
        self.scroll.setMaximumHeight(460)
        self.scroll.viewport().setStyleSheet("background: transparent;")

        self.items_widget = QWidget()
        self.items_widget.setStyleSheet("background: transparent;")
        self.items_layout = QVBoxLayout(self.items_widget)
        self.items_layout.setContentsMargins(0, 4, 6, 4)
        self.items_layout.setSpacing(10)
        self.scroll.setWidget(self.items_widget)
        root.addWidget(self.scroll)

        # Footer row
        footer = QHBoxLayout()
        footer.setContentsMargins(0, 4, 0, 0)
        footer.addStretch()

        self.cta_btn = QPushButton("Got it")
        self.cta_btn.setObjectName("wn_cta_btn")
        self.cta_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.cta_btn.setMinimumHeight(34)
        self.cta_btn.clicked.connect(self.dismissed.emit)
        footer.addWidget(self.cta_btn)
        root.addLayout(footer)

    def set_content(self, version: str, entry: dict):
        self._version = str(version or "").strip().lstrip("vV")
        self._entry = entry or {}
        self.version_badge.setText(f"v{self._version}")
        self.title_lbl.setText(self._entry.get("title", f"v{self._version}"))
        subtitle = self._entry.get("subtitle", "")
        self.subtitle_lbl.setText(subtitle)
        self.subtitle_lbl.setVisible(bool(subtitle))
        self.cta_btn.setText(self._entry.get("cta", "Got it"))
        self._rebuild_items()

    def _rebuild_items(self):
        clear_layout(self.items_layout)
        theme = THEMES.get(self._theme_name.lower().strip(), THEMES["gold"])
        font = FONTS.get(self._font_key.lower().strip(), FONTS["standard"])
        primary = theme["primary"]

        items = (self._entry or {}).get("items") or []
        for text in items:
            row = QWidget()
            row.setStyleSheet("background: transparent;")
            rl = QHBoxLayout(row)
            rl.setContentsMargins(0, 0, 0, 0)
            rl.setSpacing(10)
            rl.setAlignment(Qt.AlignmentFlag.AlignTop)

            dot = QLabel("●")
            dot.setFixedWidth(12)
            dot.setAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
            dot.setStyleSheet(
                f"color: {primary}; font-size: 8px; padding-top: 5px; background: transparent;"
            )
            rl.addWidget(dot)

            lbl = QLabel(str(text))
            lbl.setWordWrap(True)
            lbl.setStyleSheet(
                f"color: #e2e8f0; font-family: {font}; font-size: 12px; background: transparent;"
            )
            rl.addWidget(lbl, 1)

            self.items_layout.addWidget(row)

        self.items_layout.addStretch()

    def apply_theme(self, theme_name: str = "gold", font_key: str = "standard"):
        self._theme_name = theme_name or "gold"
        self._font_key = font_key or "standard"
        c = THEMES.get(self._theme_name.lower().strip(), THEMES["gold"])
        f = FONTS.get(self._font_key.lower().strip(), FONTS["standard"])
        primary = c["primary"]
        primary_rgb = c["primary_rgb"]

        self.setStyleSheet(f"""
            QFrame#whats_new_card {{
                background-color: rgba(13, 20, 34, 250);
                border: 1px solid rgba({primary_rgb}, 0.55);
                border-radius: 14px;
            }}
            QLabel#wn_version_badge {{
                color: {primary};
                background-color: rgba({primary_rgb}, 0.14);
                border: 1px solid rgba({primary_rgb}, 0.40);
                border-radius: 5px;
                padding: 2px 8px;
                font-family: {f};
                font-size: 10px;
                font-weight: 800;
            }}
            QLabel#wn_title {{
                color: {primary};
                font-family: {f};
                font-size: 18px;
                font-weight: 900;
                background: transparent;
            }}
            QLabel#wn_subtitle {{
                color: #94a3b8;
                font-family: {f};
                font-size: 12px;
                background: transparent;
            }}
            QPushButton#wn_close_btn {{
                background: transparent;
                color: #94a3b8;
                border: 1px solid transparent;
                border-radius: 6px;
                font-size: 18px;
                font-weight: 700;
                padding: 0px;
            }}
            QPushButton#wn_close_btn:hover {{
                background: rgba(148, 163, 184, 0.14);
                color: #f8fafc;
            }}
            QPushButton#wn_cta_btn {{
                background-color: {primary};
                color: #0b1120;
                border: none;
                border-radius: 8px;
                padding: 8px 22px;
                font-family: {f};
                font-size: 12px;
                font-weight: 800;
            }}
            QPushButton#wn_cta_btn:hover {{
                background-color: rgba({primary_rgb}, 0.85);
            }}
        """)

        if self._entry is not None:
            self._rebuild_items()


class WhatsNewOverlay(QWidget):
    """Semi-transparent in-overlay backdrop centering WhatsNewCard."""

    dismissed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("whats_new_backdrop")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet(
            "QWidget#whats_new_backdrop {"
            "  background-color: rgba(5, 9, 18, 0.78);"
            "  border-radius: 13px;"
            "}"
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(36, 36, 36, 36)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.card = WhatsNewCard(self)
        self.card.dismissed.connect(self.dismiss)
        layout.addWidget(self.card, 0, Qt.AlignmentFlag.AlignCenter)

    def set_content(self, version: str, entry: dict):
        self.card.set_content(version, entry)

    def apply_theme(self, theme_name: str = "gold", font_key: str = "standard"):
        self.card.apply_theme(theme_name, font_key)

    def dismiss(self):
        if self.isVisible():
            self.hide()
            self.dismissed.emit()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if not self.card.geometry().contains(event.position().toPoint()):
                self.dismiss()
                event.accept()
                return
        super().mousePressEvent(event)


class WhatsNewDialog(QDialog):
    """Frameless modal dialog wrapping WhatsNewCard for Settings -> About."""

    def __init__(self, version: str, entry: dict, theme_name: str = "gold",
                 font_key: str = "standard", parent=None):
        super().__init__(parent)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.card = WhatsNewCard(self)
        self.card.set_content(version, entry)
        self.card.apply_theme(theme_name, font_key)
        self.card.dismissed.connect(self.accept)
        layout.addWidget(self.card)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.accept()
            event.accept()
            return
        super().keyPressEvent(event)
