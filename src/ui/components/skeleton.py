"""Reusable UI utility: animated skeleton loader with pulsing opacity effect."""

import random
from PyQt6.QtCore import QPropertyAnimation, QVariantAnimation, QEasingCurve, QTimer
from PyQt6.QtWidgets import QFrame, QGraphicsOpacityEffect


def start_icon_pulse(widget, radius=4):
    """Starts a smooth background-alpha skeleton pulse without touching QGraphicsOpacityEffect."""
    stop_icon_pulse(widget)

    def _apply_alpha(alpha):
        try:
            if getattr(widget, "_pulse_anim", None) is not anim:
                anim.stop()
                return
            widget.setStyleSheet(
                f"background-color: rgba(148, 163, 184, {float(alpha):.2f}); "
                f"border: 1px solid rgba(148, 163, 184, 0.20); "
                f"border-radius: {radius}px;"
            )
        except RuntimeError:
            try:
                anim.stop()
            except RuntimeError:
                pass

    anim = QVariantAnimation(widget)
    anim.setDuration(800)
    anim.setStartValue(0.10)
    anim.setEndValue(0.32)
    anim.setEasingCurve(QEasingCurve.Type.InOutSine)
    anim.setLoopCount(-1)
    anim.valueChanged.connect(_apply_alpha)

    widget._pulse_anim = anim
    widget.setText("")
    _apply_alpha(0.10)

    def _safe_start():
        try:
            if getattr(widget, "_pulse_anim", None) is anim:
                anim.start()
        except RuntimeError:
            pass

    QTimer.singleShot(random.randint(0, 200), _safe_start)


def stop_icon_pulse(widget):
    """Stops and cleans up any running skeleton pulse animation on widget."""
    anim = getattr(widget, "_pulse_anim", None)
    widget._pulse_anim = None
    if anim is not None:
        try:
            anim.stop()
            anim.deleteLater()
        except RuntimeError:
            pass


class QSkeleton(QFrame):
    """Animowany element 'skeleton loader' z efektem pulsowania."""

    def __init__(self, width=None, height=None, radius=6, parent=None):
        super().__init__(parent)
        self.setStyleSheet(
            f"background-color: rgba(148, 163, 184, 0.15); border-radius: {radius}px;"
        )
        if width:
            self.setFixedWidth(width)
        if height:
            self.setFixedHeight(height)

        self.effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.effect)

        self.anim = QPropertyAnimation(self.effect, b"opacity")
        self.anim.setDuration(800)
        self.anim.setStartValue(0.2)
        self.anim.setEndValue(0.5)
        self.anim.setEasingCurve(QEasingCurve.Type.InOutSine)
        self.anim.setLoopCount(-1)
        # Losowe opóźnienie startu dla naturalnego efektu
        QTimer.singleShot(random.randint(0, 300), self.anim.start)


def clear_layout(layout):
    """Recursively removes all widgets and sub-layouts from *layout*."""
    if layout is None:
        return
    while layout.count():
        item = layout.takeAt(0)
        widget = item.widget()
        
        if widget:
            widget.setParent(None)
            widget.deleteLater()
        else:
            child_layout = item.layout()
            if child_layout:
                clear_layout(child_layout)
                child_layout.deleteLater()
