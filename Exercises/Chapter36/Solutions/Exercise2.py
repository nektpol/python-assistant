"""Exercise 36.2: make a tray app reachable and provide a visible fallback."""

from PySide6.QtGui import QAction
from PySide6.QtWidgets import QApplication, QLabel, QMenu, QPushButton, QStyle, QSystemTrayIcon, QVBoxLayout, QWidget

from Exercises.Chapter31.Solutions.Gui import launch


class TrayController(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("J.A.R.V.I.S. · Tray controller")
        app = QApplication.instance()
        self.available = QSystemTrayIcon.isSystemTrayAvailable()
        app.setQuitOnLastWindowClosed(not self.available)
        self.status = QLabel("Tray active. Use its menu to reopen or quit." if self.available
                             else "System tray unavailable. Use this controller to quit.")
        self.hide_button = QPushButton("Hide to tray")
        self.hide_button.setEnabled(self.available)
        self.hide_button.clicked.connect(self.hide)
        quit_button = QPushButton("Quit")
        quit_button.clicked.connect(app.quit)

        layout = QVBoxLayout(self)
        for widget in (self.status, self.hide_button, quit_button):
            layout.addWidget(widget)
        self.tray = QSystemTrayIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon), self)
        self.tray.setToolTip("J.A.R.V.I.S. course demonstration")
        self.menu = QMenu(self)
        self.open_action = QAction("Show controller", self)
        self.open_action.triggered.connect(self.showNormal)
        quit_action = QAction("Quit J.A.R.V.I.S.", self)
        quit_action.triggered.connect(app.quit)
        self.menu.addAction(self.open_action)
        self.menu.addAction(quit_action)
        self.tray.setContextMenu(self.menu)

        # Only enter tray-backed mode if the platform reports a usable tray.
        if self.available:
            self.tray.show()
        app.aboutToQuit.connect(self.tray.hide)


def verify(window: TrayController) -> None:
    if window.available:
        window.hide_button.click()
        assert not window.isVisible()
        window.open_action.trigger()
        assert window.isVisible()
    else:
        assert window.isVisible() and not window.hide_button.isEnabled() and not window.tray.isVisible()


if __name__ == "__main__":
    raise SystemExit(launch(TrayController, verify))
