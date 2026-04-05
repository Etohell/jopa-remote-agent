from __future__ import annotations

from PySide6.QtWidgets import QFormLayout, QGroupBox, QLabel

from agent.runtime import RuntimeSnapshot


class StatusPanel(QGroupBox):
    def __init__(self) -> None:
        super().__init__("Состояние")
        self._state = QLabel("-")
        self._connection = QLabel("-")
        self._token_present = QLabel("-")
        self._pending_result = QLabel("-")
        self._last_heartbeat = QLabel("-")
        self._last_error = QLabel("-")
        self._hostname = QLabel("-")
        self._agent_name = QLabel("-")
        self._auto_start = QLabel("-")

        layout = QFormLayout()
        layout.setSpacing(10)
        layout.addRow("Режим", self._state)
        layout.addRow("Соединение", self._connection)
        layout.addRow("Токен", self._token_present)
        layout.addRow("Автозапуск", self._auto_start)
        layout.addRow("Непереданный результат", self._pending_result)
        layout.addRow("Последний heartbeat", self._last_heartbeat)
        layout.addRow("Последняя ошибка", self._last_error)
        layout.addRow("Имя хоста", self._hostname)
        layout.addRow("Имя агента", self._agent_name)
        self.setLayout(layout)
        self._last_error.setWordWrap(True)
        self._state.setStyleSheet("font-weight: 700; color: #047857;")
        self._connection.setStyleSheet("font-weight: 700;")

    def update_snapshot(self, snapshot: RuntimeSnapshot) -> None:
        self._state.setText(_format_state(snapshot.state))
        self._connection.setText(_format_connection(snapshot.connection_status))
        self._token_present.setText("Есть" if snapshot.token_present else "Нет")
        self._auto_start.setText("Включён" if getattr(snapshot, "auto_start", False) else "Выключен")
        self._pending_result.setText("Да, ждёт повторной отправки" if snapshot.pending_result_present else "Нет")
        self._last_heartbeat.setText(snapshot.last_heartbeat_at or "Никогда")
        self._last_error.setText(snapshot.last_error or "Нет")
        self._hostname.setText(snapshot.hostname or "-")
        self._agent_name.setText(snapshot.agent_name or "-")
        self._state.setStyleSheet(f"font-weight: 700; color: {_state_color(snapshot.state)};")
        self._connection.setStyleSheet(f"font-weight: 700; color: {_connection_color(snapshot.connection_status)};")
        self._pending_result.setStyleSheet("color: #b45309;" if snapshot.pending_result_present else "color: #0f172a;")
        self._last_error.setStyleSheet("color: #b91c1c;" if snapshot.last_error else "color: #0f172a;")


def _format_state(value: str) -> str:
    return {
        "idle": "Ожидание",
        "registering": "Регистрация",
        "running": "Работает",
        "stopping": "Останавливается",
        "stopped": "Остановлен",
        "error": "Ошибка",
    }.get(value, value)


def _format_connection(value: str) -> str:
    return {
        "idle": "Ожидание",
        "connecting": "Подключение",
        "registering": "Регистрация",
        "connected": "Подключено",
        "disconnected": "Нет связи",
        "stopping": "Останавливается",
        "stopped": "Остановлено",
    }.get(value, value)


def _state_color(value: str) -> str:
    return {
        "running": "#047857",
        "registering": "#0f766e",
        "stopping": "#b45309",
        "stopped": "#475569",
        "error": "#b91c1c",
    }.get(value, "#0f172a")


def _connection_color(value: str) -> str:
    return {
        "connected": "#047857",
        "connecting": "#0f766e",
        "registering": "#0f766e",
        "stopping": "#b45309",
        "stopped": "#475569",
        "disconnected": "#b91c1c",
    }.get(value, "#0f172a")
