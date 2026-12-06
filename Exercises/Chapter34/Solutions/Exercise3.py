"""Exercise 34.3: offer a direct status update instead of a fade."""

from PySide6.QtCore import QAbstractAnimation, QPropertyAnimation
from PySide6.QtWidgets import QCheckBox, QGraphicsOpacityEffect, QLabel, QPushButton, QVBoxLayout, QWidget

from Exercises.Chapter31.Solutions.Gui import launch


class MotionChoice(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("J.A.R.V.I.S. · Motion preference")
        self.reduced = QCheckBox("Reduce motion")
        self.label = QLabel("Idle")
        self.effect = QGraphicsOpacityEffect(self.label)
        self.effect.setOpacity(1.)
        self.label.setGraphicsEffect(self.effect)
        self.fade = QPropertyAnimation(self.effect, b"opacity", self)
        self.fade.setStartValue(.45)
        self.fade.setEndValue(1.)
        self.fade.setDuration(180)
        self.reduced.toggled.connect(self.preference)
        change = QPushButton("Show status")
        change.clicked.connect(lambda: self.render("Ready"))
        layout = QVBoxLayout(self)
        for widget in (self.reduced, change, self.label):
            layout.addWidget(widget)

    def preference(self, _reduced: bool) -> None:
        self.fade.stop()
        self.effect.setOpacity(1.)

    def render(self, message: str) -> None:
        # Retain exactly one animation, and finish any old transition first.
        self.preference(self.reduced.isChecked())
        self.label.setText(message)
        if not self.reduced.isChecked():
            self.fade.start()


def verify(window: MotionChoice) -> None:
    window.render("Ready")
    assert window.fade.state() == QAbstractAnimation.State.Running
    window.reduced.setChecked(True)
    window.render("Paused")
    assert window.label.text() == "Paused" and window.effect.opacity() == 1.
    assert window.fade.state() == QAbstractAnimation.State.Stopped


if __name__ == "__main__":
    raise SystemExit(launch(MotionChoice, verify))
