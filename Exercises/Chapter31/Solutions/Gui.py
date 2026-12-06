"""Shared launch helper for the course's small Qt examples."""

from collections.abc import Callable
import os
import sys

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QWidget


def launch(build: Callable[[], QWidget], verify: Callable[[QWidget], None] | None = None) -> int:
    smoke = "--smoke" in sys.argv[1:]
    if smoke:
        # Set the backend before QApplication loads its platform plugin.
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = QApplication([])
    window = build()
    window.show()
    if smoke:
        if verify is not None:
            verify(window)
        QTimer.singleShot(60, app.quit)
    return app.exec()
