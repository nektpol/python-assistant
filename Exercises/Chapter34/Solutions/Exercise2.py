"""Exercise 34.2: distinguish a completed hold from a cancellation."""

from PySide6.QtCore import QAbstractAnimation, QPropertyAnimation
from PySide6.QtWidgets import QLabel, QProgressBar, QPushButton, QVBoxLayout, QWidget

from Exercises.Chapter31.Solutions.Gui import launch


class DwellView(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("J.A.R.V.I.S. · Dwell indicator")
        self.button = QPushButton("Press and hold")
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.status = QLabel("Idle")
        self.motion = QPropertyAnimation(self.progress, b"value", self)
        self.motion.setStartValue(0)
        self.motion.setEndValue(100)
        self.motion.setDuration(650)
        self.motion.finished.connect(lambda: self.status.setText("Accepted in demo"))
        self.button.pressed.connect(self.begin)
        self.button.released.connect(self.release)
        layout = QVBoxLayout(self)
        for widget in (self.button, self.progress, self.status):
            layout.addWidget(widget)

    def begin(self) -> None:
        self.motion.stop()
        self.status.setText("Hold in progress")
        self.motion.start()

    def release(self) -> None:
        # Stopping a still-running animation cancels it. Releasing after
        # completion leaves the acceptance status visible until another hold.
        if self.motion.state() == QAbstractAnimation.State.Running:
            self.motion.stop()
            self.progress.setValue(0)
            self.status.setText("Canceled")


def verify(window: DwellView) -> None:
    window.begin()
    window.release()
    assert window.status.text() == "Canceled" and window.progress.value() == 0
    window.begin()
    window.motion.setCurrentTime(window.motion.duration())
    window.release()
    assert window.status.text() == "Accepted in demo"


if __name__ == "__main__":
    raise SystemExit(launch(DwellView, verify))
