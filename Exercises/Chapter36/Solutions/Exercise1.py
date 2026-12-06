"""Exercise 36.1: control a repeating task without closing the GUI."""

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget

from Exercises.Chapter31.Solutions.Gui import launch


class TaskController(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("J.A.R.V.I.S. · Task controller")
        self.label = QLabel("Paused")
        self.button = QPushButton("Run background ticks")
        self.button.setCheckable(True)
        self.count = 0
        self.timer = QTimer(self)
        self.timer.setInterval(200)
        self.timer.timeout.connect(self.tick)
        self.button.toggled.connect(self.toggle)
        layout = QVBoxLayout(self)
        layout.addWidget(self.button)
        layout.addWidget(self.label)

    def toggle(self, running: bool) -> None:
        if running:
            self.timer.start()
        else:
            self.timer.stop()
        self.label.setText("Running" if running else "Paused")

    def tick(self) -> None:
        self.count += 1
        self.label.setText(f"Background ticks: {self.count}")


def verify(window: TaskController) -> None:
    window.button.click()
    assert window.timer.isActive()
    window.timer.timeout.emit()
    assert window.count == 1
    window.button.click()
    assert window.isVisible() and not window.timer.isActive()


if __name__ == "__main__":
    raise SystemExit(launch(TaskController, verify))
