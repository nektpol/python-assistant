"""Exercise 36.3: keep workers separate from widgets and join them on quit."""

import os
import sys
from threading import Event, Thread

from PySide6.QtCore import QObject, QTimer, Qt, Signal, Slot
from PySide6.QtWidgets import QApplication, QLabel

from .Exercise2 import TrayController


class Worker(QObject):
    changed = Signal(int)

    def __init__(self) -> None:
        super().__init__()
        self.stop_requested = Event()
        self.thread = Thread(target=self.run, name="status-worker")

    def run(self) -> None:
        tick = 0
        # The worker waits interruptibly and emits data without touching widgets.
        while not self.stop_requested.wait(.04):
            tick += 1
            self.changed.emit(tick)

    def join(self) -> None:
        self.stop_requested.set()
        self.thread.join(timeout=2)
        if self.thread.is_alive():
            raise RuntimeError("The background task failed to stop.")


class CounterLabel(QLabel):
    @Slot(int)
    def show_count(self, value: int) -> None:
        # A queued QObject slot runs in the receiver's GUI thread. The
        # producer never calls a QWidget method directly.
        self.setText(f"Background updates: {value}")


def main() -> int:
    smoke = "--smoke" in sys.argv[1:]
    if smoke:
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = QApplication([])
    window = TrayController()
    counter = CounterLabel("Waiting for background status")
    window.layout().insertWidget(0, counter)
    worker = Worker()
    worker.changed.connect(counter.show_count, Qt.ConnectionType.QueuedConnection)
    window.show()
    worker.thread.start()
    if smoke:
        QTimer.singleShot(300, app.quit)
    try:
        code = app.exec()
    finally:
        worker.join()
        window.tray.hide()
    if smoke:
        assert counter.text().startswith("Background updates:")
        assert not worker.thread.is_alive() and not window.tray.isVisible()
        print("Observed worker updates and verified shutdown.")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
