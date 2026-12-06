"""Exercise 34.1: render explicit textual feedback with color reinforcement."""

from PySide6.QtWidgets import QComboBox, QLabel, QVBoxLayout, QWidget

from Exercises.Chapter31.Solutions.Gui import launch


COLORS = {"Idle": "#bed9fa", "Armed": "#90dec0", "Tracking lost": "#ffd98c"}


class Feedback(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("J.A.R.V.I.S. · Feedback")
        self.selector = QComboBox()
        self.selector.addItems(COLORS)
        self.label = QLabel()
        self.selector.currentTextChanged.connect(self.render)
        layout = QVBoxLayout(self)
        layout.addWidget(self.selector)
        layout.addWidget(self.label)
        self.render(self.selector.currentText())

    def render(self, label: str) -> None:
        # Keep the text meaningful even in a screenshot printed in grayscale.
        self.label.setText(label)
        self.label.setStyleSheet(f"background: #102037; color: {COLORS[label]}; padding: 10px")


def verify(window: Feedback) -> None:
    window.selector.setCurrentText("Tracking lost")
    assert window.label.text() == "Tracking lost"


if __name__ == "__main__":
    raise SystemExit(launch(Feedback, verify))
