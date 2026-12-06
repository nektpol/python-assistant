"""Exercise 32.3: keep overlay text in sync with a normal window."""

from PySide6.QtWidgets import QComboBox

from Exercises.Chapter31.Solutions.Gui import launch
from .Exercise2 import Controller


class ContextOverlay(Controller):
    def __init__(self) -> None:
        super().__init__()
        self.context = QComboBox()
        self.context.addItems(["Idle", "Navigation", "Drawing"])
        self.layout().insertWidget(0, self.context)
        self.context.currentTextChanged.connect(self.render_status)
        self.render_status(self.context.currentText())

    def render_status(self, context: str) -> None:
        # The controller owns the active mode. Changing that state schedules
        # only a repaint and does not recreate or refocus the overlay.
        self.overlay.message = f"Gesture context: {context}"
        self.overlay.update()

    def closeEvent(self, event) -> None:
        self.overlay.close()
        super().closeEvent(event)


def verify(window: ContextOverlay) -> None:
    window.toggle.click()
    window.context.setCurrentText("Drawing")
    assert window.overlay.isVisible() and window.overlay.message.endswith("Drawing")
    window.close()
    assert not window.overlay.isVisible()


if __name__ == "__main__":
    raise SystemExit(launch(ContextOverlay, verify))
