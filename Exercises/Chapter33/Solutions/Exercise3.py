"""Exercise 33.3: draw and interact with a sandbox radial menu."""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QWidget

from Exercises.Chapter31.Solutions.Gui import launch
from .Exercise1 import LABELS
from .Exercise2 import MenuState


class Menu(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("J.A.R.V.I.S. · Radial menu")
        self.setMouseTracking(True)
        self.resize(330, 330)
        self.setMinimumSize(300, 300)
        self.state = MenuState()
        self.status = "Click a sector to select"

    def center(self) -> QPointF:
        return QPointF(self.width() / 2, self.height() / 2)

    def move_choice(self, point: QPointF) -> None:
        delta = point - self.center()
        self.state.hover(delta.x(), delta.y())
        self.update()

    def mouseMoveEvent(self, event) -> None:
        self.move_choice(event.position())

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.move_choice(event.position())
            selected = self.state.commit()
            self.status = f"Selected: {selected}" if selected else "No sector selected"
            self.update()

    def leaveEvent(self, event) -> None:
        self.state.cancel()
        self.update()
        super().leaveEvent(event)

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), QColor("#101a28"))
        center = self.center()
        painter.setPen(QPen(QColor("#6688a8"), 2))
        painter.drawEllipse(center, 120, 120)
        painter.drawEllipse(center, 35, 35)
        for index, (dx, dy) in enumerate(((77, 0), (0, 77), (-77, 0), (0, -77))):
            rect = QRectF(center.x() + dx - 27, center.y() + dy - 13, 54, 26)
            if self.state.active == index:
                painter.fillRect(rect, QColor("#205388"))
            painter.setPen(QColor("#eaf3ff"))
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, LABELS[index])
        painter.drawText(QRectF(0, self.height() - 34, self.width(), 26), Qt.AlignmentFlag.AlignCenter, self.status)
        painter.end()


def verify(menu: Menu) -> None:
    menu.move_choice(menu.center() + QPointF(80, 0))
    assert menu.state.active == 0 and menu.state.commit() == "Next"
    menu.move_choice(menu.center())
    assert menu.state.active is None


if __name__ == "__main__":
    raise SystemExit(launch(Menu, verify))
