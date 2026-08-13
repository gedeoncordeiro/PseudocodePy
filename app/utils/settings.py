"""Persistência de configurações do usuário usando QSettings.

As configurações ficam em ~/.config/PseudocodePy/PseudocodePy.conf (Linux).
"""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import QSettings

from app.utils.constants import DEFAULT_SETTINGS, ORGANIZATION, APP_NAME


class AppSettings:
    """Camada tipada sobre QSettings para ler/gravar preferências."""

    def __init__(self) -> None:
        self._settings = QSettings(ORGANIZATION, APP_NAME)

    # -------------------------------------------------------------- genérico
    def get(self, key: str, default: Any = None) -> Any:
        value = self._settings.value(key, default)
        if value is None and default is None:
            value = DEFAULT_SETTINGS.get(key)
        return value

    def set(self, key: str, value: Any) -> None:
        self._settings.setValue(key, value)
        self._settings.sync()

    # ------------------------------------------------------------ tipados
    @property
    def theme(self) -> str:
        return str(self.get("theme", DEFAULT_SETTINGS["theme"]))

    @theme.setter
    def theme(self, value: str) -> None:
        self.set("theme", value)

    @property
    def font_family(self) -> str:
        return str(self.get("font_family", DEFAULT_SETTINGS["font_family"]))

    @font_family.setter
    def font_family(self, value: str) -> None:
        self.set("font_family", value)

    @property
    def font_size(self) -> int:
        try:
            return int(self.get("font_size", DEFAULT_SETTINGS["font_size"]))
        except (TypeError, ValueError):
            return int(DEFAULT_SETTINGS["font_size"])

    @font_size.setter
    def font_size(self, value: int) -> None:
        self.set("font_size", value)

    @property
    def tab_width(self) -> int:
        try:
            return int(self.get("tab_width", DEFAULT_SETTINGS["tab_width"]))
        except (TypeError, ValueError):
            return int(DEFAULT_SETTINGS["tab_width"])

    @tab_width.setter
    def tab_width(self, value: int) -> None:
        self.set("tab_width", value)

    @property
    def tab_spaces(self) -> bool:
        return bool(self.get("tab_spaces", DEFAULT_SETTINGS["tab_spaces"]))

    @tab_spaces.setter
    def tab_spaces(self, value: bool) -> None:
        self.set("tab_spaces", value)

    @property
    def show_line_numbers(self) -> bool:
        return bool(self.get("show_line_numbers", DEFAULT_SETTINGS["show_line_numbers"]))

    @show_line_numbers.setter
    def show_line_numbers(self, value: bool) -> None:
        self.set("show_line_numbers", value)

    @property
    def autosave(self) -> bool:
        return bool(self.get("autosave", DEFAULT_SETTINGS["autosave"]))

    @autosave.setter
    def autosave(self, value: bool) -> None:
        self.set("autosave", value)

    @property
    def confirm_close(self) -> bool:
        return bool(self.get("confirm_close", DEFAULT_SETTINGS["confirm_close"]))

    @confirm_close.setter
    def confirm_close(self, value: bool) -> None:
        self.set("confirm_close", value)

    @property
    def language(self) -> str:
        return str(self.get("language", DEFAULT_SETTINGS["language"]))

    @language.setter
    def language(self, value: str) -> None:
        self.set("language", value)
