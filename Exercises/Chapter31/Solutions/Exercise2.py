"""Exercise 31.2: bind a model's typed state signal to the view."""

from PySide6.QtCore import QObject, Signal, Slot
from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget

from .Gui import launch


class State(QObject):
    changed = Signal(bool)

    def __init__(self, parent: QObject) -> None:
        super().__init__(parent)
        self.armed = False

    @Slot(bool)
    def set_armed(self, value: bool) -> None:
        if value != self.armed:
            self.armed = value
            self.changed.emit(value)


class Control(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("J.A.R.V.I.S. · State control")
        self.model = State(self)
        self.status = QLabel("Idle")
        self.button = QPushButton("Arm gesture input")
        self.button.setCheckable(True)
        self.button.toggled.connect(self.model.set_armed)
        self.model.changed.connect(self.render)
        layout = QVBoxLayout(self)
        layout.addWidget(self.status)
        layout.addWidget(self.button)

    def render(self, armed: bool) -> None:
        self.status.setText("Armed" if armed else "Idle")


def verify(window: Control) -> None:
    events = []
    window.model.changed.connect(events.append)
    window.button.click()
    window.model.set_armed(True)  # Repeating the same request emits nothing.
    assert window.status.text() == "Armed" and events == [True]


if __name__ == "__main__":
    raise SystemExit(launch(Control, verify))
