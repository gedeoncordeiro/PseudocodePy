"""Console da IDE: saída do programa, entrada do usuário e mensagens.

A entrada é feita por um campo de texto na parte inferior que fica habilitado
apenas quando o interpretador solicita um ``leia()``. A janela permanece
responsiva porque a execução roda em uma QThread.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QTextCharFormat, QTextCursor
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class ConsoleWidget(QWidget):
    """Console de saída + campo de entrada."""

    input_submitted = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._waiting_input = False

        self._output = QPlainTextEdit()
        self._output.setReadOnly(True)
        self._output.setMaximumBlockCount(100000)
        self._output.setLineWrapMode(QPlainTextEdit.WidgetWidth)

        self._prompt_label = QLabel("")
        self._input_edit = QLineEdit()
        self._input_edit.setPlaceholderText("Digite aqui a entrada do programa...")
        self._send_button = QPushButton("Enviar")

        self._input_edit.setEnabled(False)
        self._send_button.setEnabled(False)

        input_row = QHBoxLayout()
        input_row.addWidget(self._prompt_label)
        input_row.addWidget(self._input_edit, 1)
        input_row.addWidget(self._send_button)

        buttons_row = QHBoxLayout()
        clear_button = QPushButton("Limpar")
        copy_button = QPushButton("Copiar")
        save_button = QPushButton("Salvar saída...")
        clear_button.clicked.connect(self.clear)
        copy_button.clicked.connect(self.copy_output)
        save_button.clicked.connect(self.save_output)
        buttons_row.addWidget(clear_button)
        buttons_row.addWidget(copy_button)
        buttons_row.addWidget(save_button)
        buttons_row.addStretch(1)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.addWidget(self._output, 1)
        layout.addLayout(input_row)
        layout.addLayout(buttons_row)

        self._input_edit.returnPressed.connect(self._submit_input)
        self._send_button.clicked.connect(self._submit_input)

    # ----------------------------------------------------------- saída
    def append_output(self, text: str) -> None:
        self._append_text(text, QColor("#d4d4d4"))

    def append_error(self, text: str) -> None:
        self._append_text(text, QColor("#f48771"))

    def append_success(self, text: str) -> None:
        self._append_text(text, QColor("#4ec9b0"))

    def append_message(self, text: str) -> None:
        self._append_text(text, QColor("#9cdcfe"))

    def _append_text(self, text: str, color: QColor) -> None:
        cursor = self._output.textCursor()
        cursor.movePosition(QTextCursor.End)
        char_format = QTextCharFormat()
        char_format.setForeground(color)
        cursor.insertText(text, char_format)
        self._output.setTextCursor(cursor)
        self._output.ensureCursorVisible()

    def clear(self) -> None:
        self._output.clear()

    def copy_output(self) -> None:
        if self._output.textCursor().hasSelection():
            self._output.copy()
        else:
            self._output.selectAll()
            self._output.copy()

    def save_output(self) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self, "Salvar saída", str(Path.home() / "saida.txt"), "Texto (*.txt)"
        )
        if path:
            Path(path).write_text(self._output.toPlainText(), encoding="utf-8")

    # ----------------------------------------------------------- entrada
    def request_input(self, prompt: str) -> None:
        """Habilita o campo de entrada (chamado pela QThread de execução)."""
        self._waiting_input = True
        self._prompt_label.setText(prompt or "\u00bb ")
        self._input_edit.setEnabled(True)
        self._send_button.setEnabled(True)
        self._input_edit.setFocus()

    def finish_input(self) -> None:
        """Desabilita o campo de entrada quando não há leia() pendente."""
        self._waiting_input = False
        self._input_edit.setEnabled(False)
        self._send_button.setEnabled(False)
        self._prompt_label.setText("")
        self._input_edit.clear()

    def _submit_input(self) -> None:
        if not self._waiting_input:
            return
        value = self._input_edit.text()
        self.append_output(value + "\n")
        self._input_edit.clear()
        self._waiting_input = False
        self._input_edit.setEnabled(False)
        self._send_button.setEnabled(False)
        self._prompt_label.setText("")
        self.input_submitted.emit(value)
