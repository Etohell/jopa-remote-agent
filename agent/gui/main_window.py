from __future__ import annotations

from pathlib import Path
import webbrowser

from PySide6.QtCore import QEvent, QTimer
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QMainWindow,
    QMessageBox,
    QStyle,
    QVBoxLayout,
    QWidget,
)

from agent.config import AgentConfig, default_config, load_or_create_config, runtime_log_path
from agent.gui.signals import RuntimeThread
from agent.gui.tray import AgentTray
from agent.gui.widgets.config_form import ConfigForm
from agent.gui.widgets.log_view import LogView
from agent.gui.widgets.status_panel import StatusPanel
from agent.runtime import AgentRuntime, RuntimeSnapshot
from agent.utils.autostart import sync_autostart


class MainWindow(QMainWindow):
    def __init__(self, config_path: Path) -> None:
        super().__init__()
        self._config_path = config_path
        self._runtime = AgentRuntime(config_path)
        self._runtime_thread: RuntimeThread | None = None
        self._current_config = default_config()
        self._current_snapshot = self._runtime.snapshot
        self._is_exiting = False
        self._close_to_tray_hint_shown = False

        self.setWindowTitle("JOPA Агент")
        self.resize(980, 700)

        self.status_panel = StatusPanel()
        self.config_form = ConfigForm()
        self.log_view = LogView()
        self.log_view.setMinimumHeight(260)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)

        top_row = QHBoxLayout()
        top_row.setSpacing(12)
        top_row.addWidget(self.status_panel, 1)
        top_row.addWidget(self.config_form, 1)

        layout.addLayout(top_row)
        layout.addWidget(self.log_view, 1)
        self.setCentralWidget(container)

        self._tray = self._create_tray()
        self._connect_signals()
        self.log_view.load_from_file(runtime_log_path(self._config_path))
        self._load_initial_config()

    def closeEvent(self, event: QCloseEvent) -> None:
        if self._is_exiting:
            super().closeEvent(event)
            return

        if self._tray is None:
            self._handle_exit()
            event.accept()
            return

        event.ignore()
        self.hide()
        if not self._close_to_tray_hint_shown:
            self._tray.show_notification("JOPA", "Агент продолжает работать в системном трее.")
            self._close_to_tray_hint_shown = True

    def changeEvent(self, event: QEvent) -> None:
        super().changeEvent(event)
        if event.type() == QEvent.WindowStateChange and self.isMinimized() and self._tray is not None:
            QTimer.singleShot(0, self.hide)

    def _connect_signals(self) -> None:
        self.config_form.save_requested.connect(self._handle_save)
        self.config_form.open_host_requested.connect(self._handle_open_host)
        self.config_form.start_requested.connect(self._handle_start)
        self.config_form.register_requested.connect(self._handle_register_and_start)
        self.config_form.stop_requested.connect(self._handle_stop)

    def _create_tray(self) -> AgentTray | None:
        if not AgentTray.isSystemTrayAvailable():
            return None

        icon = self.style().standardIcon(QStyle.SP_ComputerIcon)
        tray = AgentTray(icon, self)
        tray.show_requested.connect(self._show_window)
        tray.start_requested.connect(self._handle_start)
        tray.stop_requested.connect(self._handle_stop)
        tray.exit_requested.connect(self._handle_exit)
        tray.show()
        return tray

    def _load_initial_config(self) -> None:
        try:
            self._current_config = self._runtime.load_current_config(create_if_missing=True)
            sync_autostart(self._current_config.auto_start, self._config_path)
            self.log_view.append_entry("INFO", f"Config ready at {self._config_path}")
        except Exception as exc:
            self._current_config = default_config()
            self._runtime.preview_config(self._current_config)
            self.log_view.append_entry("ERROR", f"Could not load config: {exc}")
            QMessageBox.warning(
                self,
                "Ошибка конфигурации",
                f"Не удалось загрузить сохранённый конфиг.\n\n{exc}\n\nПока показаны значения по умолчанию.",
            )

        self._apply_snapshot(self._runtime.snapshot)
        if not self._current_config.agent_token:
            self.log_view.append_entry("INFO", "No stored token found. Waiting for first registration.")
        elif self._current_config.auto_start:
            QTimer.singleShot(250, self._handle_start)

    def _build_config_from_form(self, *, token_override: str | None | object = ...) -> AgentConfig:
        if token_override is ...:
            token = self._current_config.agent_token
        else:
            token = token_override
        return self.config_form.build_config(token)

    def _persist_form_config(self, *, token_override: str | None | object = ...) -> AgentConfig:
        config = self._build_config_from_form(token_override=token_override)
        self._current_config = self._runtime.save_current_config(config)
        sync_autostart(self._current_config.auto_start, self._config_path)
        self._apply_snapshot(self._runtime.snapshot)
        return self._current_config

    def _handle_save(self) -> None:
        if self._is_runtime_active():
            self.log_view.append_entry("WARNING", "Save requested while runtime is active")
            return

        try:
            self._persist_form_config()
        except Exception as exc:
            self.log_view.append_entry("ERROR", f"Could not save config: {exc}")
            QMessageBox.warning(self, "Ошибка сохранения", str(exc))

    def _handle_start(self) -> None:
        if self._is_runtime_active():
            self.log_view.append_entry("WARNING", "Start requested while runtime is already running")
            return

        try:
            config = self._persist_form_config()
        except Exception as exc:
            self.log_view.append_entry("ERROR", f"Could not start runtime: {exc}")
            QMessageBox.warning(self, "Ошибка запуска", str(exc))
            return

        if not config.agent_token:
            message = "No stored token is present. Use Register and Start for first bootstrap."
            self.log_view.append_entry("ERROR", message)
            QMessageBox.warning(self, "Ошибка запуска", "Токен отсутствует. Сначала зарегистрируй агент.")
            return

        self._start_runtime_thread()

    def _handle_register_and_start(self) -> None:
        if self._is_runtime_active():
            self.log_view.append_entry("WARNING", "Register requested while runtime is already running")
            return

        try:
            config = self._persist_form_config(token_override=None)
        except Exception as exc:
            self.log_view.append_entry("ERROR", f"Could not prepare registration: {exc}")
            QMessageBox.warning(self, "Ошибка регистрации", str(exc))
            return

        if not config.invite_code:
            message = "invite_code is required when agent_token is missing"
            self.log_view.append_entry("ERROR", message)
            QMessageBox.warning(self, "Ошибка регистрации", "Для регистрации нужен инвайт-код.")
            return

        self._start_runtime_thread()

    def _handle_stop(self) -> None:
        if not self._is_runtime_active():
            self.log_view.append_entry("WARNING", "Stop requested while runtime is already stopped")
            return

        if self._runtime_thread is not None:
            self._runtime_thread.request_stop()
            snapshot = self._runtime.snapshot
            self._apply_snapshot(snapshot)

    def _handle_open_host(self) -> None:
        try:
            config = self._build_config_from_form()
            url = config.normalized().host_ui_url
            if not url:
                raise ValueError("Не задан адрес Host UI.")
            webbrowser.open(url)
            self.log_view.append_entry("INFO", f"Открытие Host UI: {url}")
        except Exception as exc:
            self.log_view.append_entry("ERROR", f"Не удалось открыть Host UI: {exc}")
            QMessageBox.warning(self, "Ошибка открытия Host UI", str(exc))

    def _start_runtime_thread(self) -> None:
        placeholder = self._runtime.snapshot
        placeholder.state = "registering" if not self._current_config.agent_token else "running"
        self._apply_snapshot(placeholder)

        self._runtime_thread = RuntimeThread(self._runtime)
        self._runtime_thread.log_message.connect(self._on_log_message)
        self._runtime_thread.snapshot_changed.connect(self._on_snapshot_changed)
        self._runtime_thread.finished.connect(self._on_runtime_finished)
        self._runtime_thread.start()

    def _on_log_message(self, level: str, message: str) -> None:
        self.log_view.append_entry(level, message)
        if self._tray is not None and level.upper() in {"ERROR", "WARNING"}:
            if "task execution failed" in message.lower():
                self._tray.show_notification("JOPA", "Во время выполнения задачи произошла ошибка.")

    def _on_snapshot_changed(self, snapshot: RuntimeSnapshot) -> None:
        previous = self._current_snapshot
        self._current_snapshot = snapshot

        if snapshot.token_present != bool(self._current_config.agent_token):
            try:
                self._current_config = load_or_create_config(self._config_path)
            except Exception:
                pass

        self._apply_snapshot(snapshot)

        if self._tray is not None:
            if previous.state == "registering" and snapshot.state == "running":
                self._tray.show_notification("JOPA", "Агент зарегистрирован и запущен.")
            if previous.connection_status == "connected" and snapshot.connection_status == "disconnected" and snapshot.last_error:
                self._tray.show_notification("JOPA", snapshot.last_error)
            if previous.connection_status == "disconnected" and snapshot.connection_status == "connected":
                self._tray.show_notification("JOPA", "Связь с backend восстановлена.")

    def _on_runtime_finished(self) -> None:
        try:
            self._current_config = load_or_create_config(self._config_path)
        except Exception:
            pass

        self._apply_snapshot(self._runtime.snapshot)
        self._runtime_thread = None

        if self._is_exiting:
            if self._tray is not None:
                self._tray.hide()
            QApplication.instance().quit()

    def _apply_snapshot(self, snapshot: RuntimeSnapshot) -> None:
        self._current_snapshot = snapshot
        self.status_panel.update_snapshot(snapshot)
        self.config_form.render(self._current_config, snapshot)
        if self._tray is not None:
            self._tray.update_for_snapshot(snapshot)

    def _is_runtime_active(self) -> bool:
        return self._runtime_thread is not None and self._runtime_thread.isRunning()

    def _show_window(self) -> None:
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def _handle_exit(self) -> None:
        self._is_exiting = True
        if self._is_runtime_active() and self._runtime_thread is not None:
            self._runtime_thread.request_stop()
            self._runtime_thread.wait(5000)
            self._runtime_thread = None
        if self._tray is not None:
            self._tray.hide()
        QApplication.instance().quit()
