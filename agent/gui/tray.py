from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import QMenu, QSystemTrayIcon

from agent.runtime import RuntimeSnapshot


class AgentTray(QSystemTrayIcon):
    show_requested = Signal()
    start_requested = Signal()
    stop_requested = Signal()
    exit_requested = Signal()

    def __init__(self, icon: QIcon, parent=None) -> None:
        super().__init__(icon, parent)
        self.setToolTip("JOPA Агент")

        menu = QMenu(parent)
        self.show_action = QAction("Показать", self)
        self.start_action = QAction("Запустить", self)
        self.stop_action = QAction("Остановить", self)
        self.exit_action = QAction("Выход", self)

        menu.addAction(self.show_action)
        menu.addSeparator()
        menu.addAction(self.start_action)
        menu.addAction(self.stop_action)
        menu.addSeparator()
        menu.addAction(self.exit_action)
        self.setContextMenu(menu)

        self.show_action.triggered.connect(self.show_requested.emit)
        self.start_action.triggered.connect(self.start_requested.emit)
        self.stop_action.triggered.connect(self.stop_requested.emit)
        self.exit_action.triggered.connect(self.exit_requested.emit)
        self.activated.connect(self._handle_activated)

    def update_for_snapshot(self, snapshot: RuntimeSnapshot) -> None:
        active = snapshot.state in {"registering", "running", "stopping"}
        self.start_action.setEnabled(snapshot.token_present and not active)
        self.stop_action.setEnabled(snapshot.state in {"registering", "running", "stopping"})

    def show_notification(self, title: str, message: str) -> None:
        self.showMessage(title, message, QSystemTrayIcon.Information, 3000)

    def _handle_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason in {QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick, QSystemTrayIcon.MiddleClick}:
            self.show_requested.emit()
