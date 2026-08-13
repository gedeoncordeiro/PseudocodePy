"""Tela de configurações do PseudocodePy."""

from __future__ import annotations

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from app.utils.constants import LANGUAGES, THEMES
from app.utils.settings import AppSettings

FONTS = [
    "Monospace",
    "DejaVu Sans Mono",
    "Liberation Mono",
    "Ubuntu Mono",
    "Noto Sans Mono",
    "Courier New",
    "Consolas",
]


class SettingsDialog(QDialog):
    """Diálogo de preferências (tema, fonte, tabulação, comportamento)."""

    def __init__(self, app_settings: AppSettings, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._app_settings = app_settings
        self.setWindowTitle("Configurações")
        self.setMinimumWidth(420)

        layout = QVBoxLayout(self)

        form = QFormLayout()
        self._theme_combo = QComboBox()
        for theme in THEMES:
            label = "Escuro" if theme == "dark" else "Claro"
            self._theme_combo.addItem(label, theme)

        self._font_combo = QComboBox()
        self._font_combo.addItems(FONTS)

        self._font_size_spin = QSpinBox()
        self._font_size_spin.setRange(6, 40)

        self._tab_width_spin = QSpinBox()
        self._tab_width_spin.setRange(1, 16)

        self._tab_spaces_check = QCheckBox("Usar espaços no lugar de tabulação")

        self._line_numbers_check = QCheckBox("Mostrar números das linhas")
        self._autosave_check = QCheckBox("Salvar automaticamente")
        self._confirm_close_check = QCheckBox("Perguntar antes de fechar")

        self._language_combo = QComboBox()
        for lang in LANGUAGES:
            label = "Português (Brasil)" if lang == "pt-BR" else lang
            self._language_combo.addItem(label, lang)

        form.addRow("Tema:", self._theme_combo)
        form.addRow("Fonte do editor:", self._font_combo)
        form.addRow("Tamanho da fonte:", self._font_size_spin)
        form.addRow("Tabulação (espaços):", self._tab_width_spin)
        form.addRow("", self._tab_spaces_check)
        form.addRow("", self._line_numbers_check)
        form.addRow("", self._autosave_check)
        form.addRow("", self._confirm_close_check)
        form.addRow("Idioma:", self._language_combo)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(self._apply_and_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self._load_settings()

    def _load_settings(self) -> None:
        theme_index = self._theme_combo.findData(self._app_settings.theme)
        if theme_index >= 0:
            self._theme_combo.setCurrentIndex(theme_index)
        font_index = self._font_combo.findText(self._app_settings.font_family)
        if font_index >= 0:
            self._font_combo.setCurrentIndex(font_index)
        self._font_size_spin.setValue(self._app_settings.font_size)
        self._tab_width_spin.setValue(self._app_settings.tab_width)
        self._tab_spaces_check.setChecked(self._app_settings.tab_spaces)
        self._line_numbers_check.setChecked(self._app_settings.show_line_numbers)
        self._autosave_check.setChecked(self._app_settings.autosave)
        self._confirm_close_check.setChecked(self._app_settings.confirm_close)
        lang_index = self._language_combo.findData(self._app_settings.language)
        if lang_index >= 0:
            self._language_combo.setCurrentIndex(lang_index)

    def _apply_and_accept(self) -> None:
        self._app_settings.theme = self._theme_combo.currentData()
        self._app_settings.font_family = self._font_combo.currentText()
        self._app_settings.font_size = self._font_size_spin.value()
        self._app_settings.tab_width = self._tab_width_spin.value()
        self._app_settings.tab_spaces = self._tab_spaces_check.isChecked()
        self._app_settings.show_line_numbers = self._line_numbers_check.isChecked()
        self._app_settings.autosave = self._autosave_check.isChecked()
        self._app_settings.confirm_close = self._confirm_close_check.isChecked()
        self._app_settings.language = self._language_combo.currentData()
        self.accept()
