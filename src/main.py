"""
DivertiAimbot V2 — entry point.

Usage:  python main.py   (from inside src/)
"""

import sys
import os

# Allow sibling-package imports (core, gui, utils) when running directly
sys.path.insert(0, os.path.dirname(__file__))

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt

from gui.main_window import MainWindow
from gui.tray import TrayIcon
from core.worker import AimbotWorker


def main():
    # High-DPI awareness
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)   # keep running when window is hidden to tray

    # Build GUI
    window = MainWindow()
    tray   = TrayIcon(window, app)
    window._tray = tray   # let window update the tray icon colour
    tray.show()
    window.show()

    # Start aimbot worker thread
    worker = AimbotWorker()
    window.attach_worker(worker)
    worker.start()

    ret = app.exec_()

    # Clean shutdown
    worker.stop()
    worker.wait(3000)

    sys.exit(ret)


if __name__ == "__main__":
    main()
