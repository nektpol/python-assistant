"""Exercise 31.3: update a preview status on a nonblocking timer."""

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget

from .Gui import launch


class Status(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("J.A.R.V.I.S. · Simulated preview")
        self.frames = 0
        self.label = QLabel("Preview paused")
        self.toggle = QPushButton("Run")
        self.toggle.setCheckable(True)
        self.timer = QTimer(self)
        self.timer.setInterval(100)
        self.timer.timeout.connect(self.tick)
        self.toggle.toggled.connect(self.run)
        layout = QVBoxLayout(self)
        layout.addWidget(self.label)
        layout.addWidget(self.toggle)

    def run(self, running: bool) -> None:
        # A timer leaves the GUI available for input between callbacks.
        if running:
            self.timer.start()
        else:
            self.timer.stop()
            self.label.setText("Preview paused")

    def tick(self) -> None:
        self.frames += 1
        self.label.setText(f"Simulated frames: {self.frames}")


def verify(window: Status) -> None:
    window.toggle.click()
    assert window.timer.isActive()
    window.timer.timeout.emit()
    assert window.label.text().endswith("1")
    window.toggle.click()
    assert not window.timer.isActive()


if __name__ == "__main__":
    raise SystemExit(launch(Status, verify))
