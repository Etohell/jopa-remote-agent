from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QCheckBox, QFormLayout, QGroupBox, QHBoxLayout, QLabel, QLineEdit, QPushButton, QSpinBox, QVBoxLayout

from agent.config import AgentConfig
from agent.runtime import RuntimeSnapshot


class ConfigForm(QGroupBox):
    save_requested = Signal()
    open_host_requested = Signal()
    start_requested = Signal()
    register_requested = Signal()
    stop_requested = Signal()

    def __init__(self) -> None:
        super().__init__("Подключение")
        self._bootstrap_hint = QLabel(
            "Если токена ещё нет, укажи адрес сервера и инвайт-код, затем нажми «Зарегистрировать и запустить»."
        )
        self._bootstrap_hint.setWordWrap(True)
        self._bootstrap_hint.setObjectName("mutedLabel")

        self.server_url_input = QLineEdit()
        self.server_url_input.setPlaceholderText("http://127.0.0.1:8000")
        self.host_ui_url_input = QLineEdit()
        self.host_ui_url_input.setPlaceholderText("http://127.0.0.1:4173")
        self.invite_code_input = QLineEdit()
        self.invite_code_input.setPlaceholderText("INVITE-CODE")
        self.agent_name_input = QLineEdit()
        self.agent_name_input.setPlaceholderText("JOPA")
        self.poll_interval_input = QSpinBox()
        self.poll_interval_input.setRange(1, 3600)
        self.poll_interval_input.setSuffix(" сек")
        self.auto_start_checkbox = QCheckBox("Запускать вместе с Windows")
        self.token_value = QLabel("-")
        self.token_value.setWordWrap(True)

        form_layout = QFormLayout()
        form_layout.setSpacing(10)
        form_layout.addRow("Адрес сервера", self.server_url_input)
        form_layout.addRow("Адрес хост-панели", self.host_ui_url_input)
        form_layout.addRow("Инвайт-код", self.invite_code_input)
        form_layout.addRow("Имя агента", self.agent_name_input)
        form_layout.addRow("Интервал опроса", self.poll_interval_input)
        form_layout.addRow("", self.auto_start_checkbox)
        form_layout.addRow("Токен", self.token_value)

        self.save_button = QPushButton("Сохранить")
        self.save_button.setObjectName("secondaryButton")
        self.open_host_button = QPushButton("Открыть хост")
        self.open_host_button.setObjectName("secondaryButton")
        self.register_button = QPushButton("Зарегистрировать и запустить")
        self.start_button = QPushButton("Запустить")
        self.stop_button = QPushButton("Остановить")
        self.stop_button.setObjectName("dangerButton")

        button_row = QHBoxLayout()
        button_row.setSpacing(8)
        button_row.addWidget(self.save_button)
        button_row.addWidget(self.open_host_button)
        button_row.addStretch(1)
        button_row.addWidget(self.register_button)
        button_row.addWidget(self.start_button)
        button_row.addWidget(self.stop_button)

        container = QVBoxLayout()
        container.setSpacing(12)
        container.addWidget(self._bootstrap_hint)
        container.addLayout(form_layout)
        container.addLayout(button_row)
        self.setLayout(container)

        self.save_button.clicked.connect(self.save_requested.emit)
        self.open_host_button.clicked.connect(self.open_host_requested.emit)
        self.register_button.clicked.connect(self.register_requested.emit)
        self.start_button.clicked.connect(self.start_requested.emit)
        self.stop_button.clicked.connect(self.stop_requested.emit)

    def build_config(self, existing_token: str | None) -> AgentConfig:
        return AgentConfig(
            server_url=self.server_url_input.text(),
            host_ui_url=self.host_ui_url_input.text() or None,
            agent_token=existing_token,
            invite_code=self.invite_code_input.text() or None,
            agent_name=self.agent_name_input.text() or None,
            poll_interval=int(self.poll_interval_input.value()),
            auto_start=self.auto_start_checkbox.isChecked(),
        )

    def render(self, config: AgentConfig, snapshot: RuntimeSnapshot) -> None:
        self.server_url_input.setText(config.server_url)
        self.host_ui_url_input.setText(config.host_ui_url or "")
        self.invite_code_input.setText(config.invite_code or "")
        self.agent_name_input.setText(config.agent_name or "")
        self.poll_interval_input.setValue(config.poll_interval)
        self.auto_start_checkbox.setChecked(config.auto_start)
        self.token_value.setText(_mask_token(config.agent_token))

        running = snapshot.state in {"registering", "running", "stopping"}
        fields_enabled = not running

        self._bootstrap_hint.setVisible(not bool(config.agent_token))
        self.server_url_input.setEnabled(fields_enabled)
        self.host_ui_url_input.setEnabled(fields_enabled)
        self.invite_code_input.setEnabled(fields_enabled)
        self.agent_name_input.setEnabled(fields_enabled)
        self.poll_interval_input.setEnabled(fields_enabled)
        self.auto_start_checkbox.setEnabled(fields_enabled)
        self.save_button.setEnabled(fields_enabled)
        self.open_host_button.setEnabled(bool(self.server_url_input.text().strip()))

        self.register_button.setVisible(not bool(config.agent_token))
        self.start_button.setVisible(bool(config.agent_token))
        self.register_button.setEnabled(fields_enabled and not bool(config.agent_token))
        self.start_button.setEnabled(fields_enabled and bool(config.agent_token))
        self.stop_button.setEnabled(snapshot.state in {"registering", "running", "stopping"})


def _mask_token(token: str | None) -> str:
    if not token:
        return "Не зарегистрирован"
    if len(token) <= 10:
        return "*" * len(token)
    return f"{token[:4]}...{token[-4:]}"
