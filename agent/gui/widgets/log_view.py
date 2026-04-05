from __future__ import annotations

from datetime import datetime
from pathlib import Path

from PySide6.QtWidgets import QGroupBox, QPlainTextEdit, QVBoxLayout


class LogView(QGroupBox):
    def __init__(self) -> None:
        super().__init__("Логи")
        self._text = QPlainTextEdit()
        self._text.setReadOnly(True)
        self._text.document().setMaximumBlockCount(500)

        layout = QVBoxLayout()
        layout.addWidget(self._text)
        self.setLayout(layout)

    def append_entry(self, level: str, message: str) -> None:
        timestamp = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S")
        translated = _translate_message(message)
        self._text.appendPlainText(f"[{timestamp}] {level.upper():<7} {translated}")
        scrollbar = self._text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def load_from_file(self, path: Path, *, tail_lines: int = 200) -> None:
        if not path.exists():
            return
        try:
            lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()[-tail_lines:]
        except OSError:
            return
        if not lines:
            return
        self._text.setPlainText("\n".join(lines))
        scrollbar = self._text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())


def _translate_message(message: str) -> str:
    replacements = {
        "Config loaded from ": "Конфиг загружен: ",
        "Config saved to ": "Конфиг сохранён: ",
        "Config ready at ": "Конфиг готов: ",
        "Could not load config: ": "Не удалось загрузить конфиг: ",
        "No stored token found. Waiting for first registration.": "Токен не найден. Ожидание первой регистрации.",
        "Save requested while runtime is active": "Сохранение запрошено во время работы агента.",
        "Could not save config: ": "Не удалось сохранить конфиг: ",
        "Start requested while runtime is already running": "Запуск запрошен, но агент уже работает.",
        "Could not start runtime: ": "Не удалось запустить агент: ",
        "No stored token is present. Use Register and Start for first bootstrap.": "Токен отсутствует. Для первого запуска используй регистрацию.",
        "Register requested while runtime is already running": "Регистрация запрошена, но агент уже работает.",
        "Could not prepare registration: ": "Не удалось подготовить регистрацию: ",
        "invite_code is required when agent_token is missing": "При отсутствии токена нужен инвайт-код.",
        "Stop requested while runtime is already stopped": "Остановка запрошена, но агент уже остановлен.",
        "Stop requested while runtime is not running": "Остановка запрошена, когда агент не запущен.",
        "Stop requested": "Запрошена остановка.",
        "Registering agent with backend": "Регистрация агента в backend.",
        "Agent runtime started": "Агент запущен.",
        "Backend connection available": "Соединение с backend восстановлено.",
        "Network error while talking to backend: ": "Сетевая ошибка при работе с backend: ",
        "Unexpected agent loop error: ": "Неожиданная ошибка цикла агента: ",
        "Agent runtime stopped": "Агент остановлен.",
    }
    for source, target in replacements.items():
        if message.startswith(source):
            return f"{target}{message[len(source):]}"
    return message
