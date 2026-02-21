"""
System tray icon + context menu.

The icon is rendered programmatically as a circle so no image file is needed.
"""

from PyQt5.QtWidgets import QSystemTrayIcon, QMenu, QAction, QApplication
from PyQt5.QtGui import QIcon, QPixmap, QPainter, QColor, QBrush
from PyQt5.QtCore import Qt


def _make_icon(color: str = "#7c3aed", size: int = 32) -> QIcon:
    """Draw a filled circle as the tray icon."""
    pix = QPixmap(size, size)
    pix.fill(Qt.transparent)
    painter = QPainter(pix)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setBrush(QBrush(QColor(color)))
    painter.setPen(Qt.NoPen)
    painter.drawEllipse(2, 2, size - 4, size - 4)
    painter.end()
    return QIcon(pix)


class TrayIcon(QSystemTrayIcon):
    def __init__(self, window, app: QApplication, parent=None):
        super().__init__(_make_icon(), parent)
        self._window = window
        self._app    = app
        self.setToolTip("DivertiAimbot V2.0")

        menu = QMenu()

        self._toggle_action = QAction("⏸  Aimbot: OFF", menu)
        self._toggle_action.triggered.connect(self._on_toggle)
        menu.addAction(self._toggle_action)

        menu.addSeparator()

        show_action = QAction("🖥  Show window", menu)
        show_action.triggered.connect(self._on_show)
        menu.addAction(show_action)

        quit_action = QAction("✕  Quit", menu)
        quit_action.triggered.connect(app.quit)
        menu.addAction(quit_action)

        self.setContextMenu(menu)
        self.activated.connect(self._on_activated)

    def set_aimbot_state(self, active: bool):
        if active:
            self._toggle_action.setText("▶  Aimbot: ON")
            self.setIcon(_make_icon("#22c55e"))   # green
        else:
            self._toggle_action.setText("⏸  Aimbot: OFF")
            self.setIcon(_make_icon("#7c3aed"))   # purple

    def _on_toggle(self):
        self._window.toggle_aimbot()

    def _on_show(self):
        self._window.show()
        self._window.raise_()
        self._window.activateWindow()

    def _on_activated(self, reason):
        if reason == QSystemTrayIcon.DoubleClick:
            self._on_show()
