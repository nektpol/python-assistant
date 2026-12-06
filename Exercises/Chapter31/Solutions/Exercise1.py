"""Exercise 31.1: connect widget buttons to a numeric state."""

from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget

from .Gui import launch


class Counter(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("J.A.R.V.I.S. · Counter")
        self.count = 0
        self.label = QLabel("Frames: 0")
        self.increment = QPushButton("Add a frame")
        layout = QVBoxLayout(self)
        layout.addWidget(self.label)
        layout.addWidget(self.increment)
        self.increment.clicked.connect(self.step)

    def step(self) -> None:
        # Keep the counter as data. The label is a view of that value.
        self.count += 1
        self.label.setText(f"Frames: {self.count}")


def verify(window: Counter) -> None:
    window.increment.click()
    assert window.count == 1 and window.label.text() == "Frames: 1"


if __name__ == "__main__":
    raise SystemExit(launch(Counter, verify))
