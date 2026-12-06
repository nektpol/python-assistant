"""Exercise 32.2: paint an overlay that passes pointer input through."""

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QColor, QGuiApplication, QPainter
from PySide6.QtWidgets import QPushButton, QVBoxLayout, QWidget

from Exercises.Chapter31.Solutions.Gui import launch
from .Exercise1 import anchor


class Overlay(QWidget):
    def __init__(self, parent: QWidget) -> None:
        # TransparentForInput is a native window hint. Alpha rendering is a
        # separate attribute and on Windows pairs with a frameless window.
        super().__init__(parent, Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint |
                         Qt.WindowType.WindowTransparentForInput | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.message = "J.A.R.V.I.S. ready"
        self.setGeometry(anchor(QGuiApplication.primaryScreen().availableGeometry(), QSize(230, 64)))

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(21, 33, 54, 220))
        painter.drawRoundedRect(self.rect(), 12, 12)
        painter.setPen(QColor("#eef6ff"))
        painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, self.message)
        painter.end()


class Controller(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Overlay controller")
        self.overlay = Overlay(self)
        self.toggle = QPushButton("Show status overlay")
        self.toggle.setCheckable(True)
        self.toggle.toggled.connect(self.overlay.setVisible)
        QVBoxLayout(self).addWidget(self.toggle)


def verify(window: Controller) -> None:
    assert bool(window.overlay.windowFlags() & Qt.WindowType.WindowTransparentForInput)
    window.toggle.click()
    assert window.overlay.isVisible()
    window.toggle.click()
    assert not window.overlay.isVisible()


if __name__ == "__main__":
    raise SystemExit(launch(Controller, verify))
