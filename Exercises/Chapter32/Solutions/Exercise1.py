"""Exercise 32.1: place a widget relative to the available display area."""

from PySide6.QtCore import QRect, QSize
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QLabel

from Exercises.Chapter31.Solutions.Gui import launch


def anchor(area: QRect, size: QSize, gap: int = 16) -> QRect:
    # Fit the widget first, then apply the margin where there is room.
    width, height = min(area.width(), size.width()), min(area.height(), size.height())
    return QRect(max(area.x(), area.x() + area.width() - gap - width),
                 max(area.y(), area.y() + area.height() - gap - height), width, height)


def build() -> QLabel:
    widget = QLabel("Status rectangle")
    widget.setWindowTitle("J.A.R.V.I.S. · Position preview")
    widget.setGeometry(anchor(QGuiApplication.primaryScreen().availableGeometry(), QSize(210, 80)))
    return widget


def verify(_widget) -> None:
    area = QRect(-1280, 0, 1280, 1024)
    placed = anchor(area, QSize(240, 80))
    assert placed == QRect(-256, 928, 240, 80) and area.contains(placed)


if __name__ == "__main__":
    raise SystemExit(launch(build, verify))
