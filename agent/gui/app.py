from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from agent.gui.main_window import MainWindow


APP_STYLESHEET = """
QWidget {
    background: #eef2ef;
    color: #111827;
    font-family: "Segoe UI";
    font-size: 12px;
}
QMainWindow {
    background: #eef2ef;
}
QGroupBox {
    border: 1px solid #d8dee4;
    border-radius: 16px;
    margin-top: 12px;
    padding: 14px;
    background: #fbfcfc;
    font-weight: 600;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    color: #047857;
}
QLineEdit, QSpinBox, QPlainTextEdit {
    background: #ffffff;
    border: 1px solid #cfd8d3;
    border-radius: 10px;
    padding: 8px;
    selection-background-color: #86efac;
}
QPlainTextEdit {
    background: #111827;
    color: #d1fae5;
    border: 1px solid #1f2937;
}
QPushButton {
    background: #047857;
    color: white;
    border: none;
    border-radius: 10px;
    padding: 8px 14px;
    font-weight: 600;
}
QPushButton:hover {
    background: #065f46;
}
QPushButton:disabled {
    background: #cbd5d1;
    color: #6b7280;
}
QPushButton#secondaryButton {
    background: #e5e7eb;
    color: #111827;
}
QPushButton#secondaryButton:hover {
    background: #d1d5db;
}
QPushButton#dangerButton {
    background: #be123c;
}
QPushButton#dangerButton:hover {
    background: #9f1239;
}
QLabel#mutedLabel {
    color: #6b7280;
}
"""


def run_gui(config_path: Path) -> int:
    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName("JOPA")
    app.setOrganizationName("JOPA MVP")
    app.setQuitOnLastWindowClosed(False)
    app.setStyle("Fusion")
    app.setStyleSheet(APP_STYLESHEET)

    window = MainWindow(config_path)
    window.show()
    window.raise_()
    window.activateWindow()
    return app.exec()
