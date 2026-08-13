"""Editor de código com números de linha, breakpoints, destaque de sintaxe,
linha de execução, correspondência de parênteses, autoindentação e busca.

Componentes:

- :class:`PseudoHighlighter`  -> destaque de sintaxe (QSyntaxHighlighter)
- :class:`LineNumberArea`     -> margem com números, breakpoints e seta
- :class:`CodeEditor`         -> o editor em si
- :class:`FindReplaceDialog`  -> localizar/substituir
"""

from __future__ import annotations

import re
from typing import Optional

from PySide6.QtCore import QRect, QSize, Qt, Signal
from PySide6.QtGui import (
    QColor,
    QFont,
    QFontMetrics,
    QKeySequence,
    QPainter,
    QTextCharFormat,
    QTextCursor,
    QTextDocument,
    QTextFormat,
    QSyntaxHighlighter,
)
from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMenu,
    QPlainTextEdit,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


# ---------------------------------------------------------------------------
# Destaque de sintaxe
# ---------------------------------------------------------------------------

def _make_palette(theme: str) -> dict:
    if theme == "light":
        return {
            "keyword": QColor("#0000ff"),
            "type": QColor("#2b91af"),
            "builtin": QColor("#795e26"),
            "boolean": QColor("#0000ff"),
            "string": QColor("#a31515"),
            "comment": QColor("#008000"),
            "number": QColor("#098658"),
            "operator": QColor("#000000"),
            "gutter_bg": QColor("#f0f0f0"),
            "gutter_text": QColor("#808080"),
            "gutter_current_bg": QColor("#e0e0e0"),
            "current_line": QColor("#e8f2ff"),
            "execution_line": QColor("#d4f0d4"),
            "execution_arrow": QColor("#107c10"),
            "bracket_match": QColor("#c8d9ff"),
        }
    return {
        "keyword": QColor("#569cd6"),
        "type": QColor("#4ec9b0"),
        "builtin": QColor("#dcdcaa"),
        "boolean": QColor("#569cd6"),
        "string": QColor("#ce9178"),
        "comment": QColor("#6a9955"),
        "number": QColor("#b5cea8"),
        "operator": QColor("#d4d4d4"),
        "gutter_bg": QColor("#252526"),
        "gutter_text": QColor("#858585"),
        "gutter_current_bg": QColor("#333333"),
        "current_line": QColor("#2b2b2b"),
        "execution_line": QColor("#264f2a"),
        "execution_arrow": QColor("#4ec9b0"),
        "bracket_match": QColor("#3a3d41"),
    }


_KEYWORDS = (
    "algoritmo|var|inicio|fimalgoritmo|se|entao|senao|fimse|enquanto|faca|"
    "fimenquanto|para|de|ate|passo|fimpara|repita|caso|escolha|outrocaso|"
    "fimescolha|funcao|fimfuncao|procedimento|fimprocedimento|retorne"
)
_TYPES = "inteiro|real|caractere|logico|vetor"
_BUILTINS = "escreva|escreval|leia"
_OPERATOR_WORDS = "e|ou|nao"


class PseudoHighlighter(QSyntaxHighlighter):
    """Destaque de sintaxe do pseudocódigo."""

    def __init__(self, document: QTextDocument) -> None:
        super().__init__(document)
        self._palette = _make_palette("dark")
        self._build_rules()

    def _build_rules(self) -> None:
        palette = self._palette

        def fmt(color: QColor, bold: bool = False, italic: bool = False) -> QTextCharFormat:
            f = QTextCharFormat()
            f.setForeground(color)
            f.setFontWeight(QFont.Bold if bold else QFont.Normal)
            f.setFontItalic(italic)
            return f

        comment_fmt = fmt(palette["comment"], italic=True)

        self._rules: list = [
            # Comentários primeiro: consomem a região e evitam destaque interno.
            (re.compile(r"//[^\n]*"), comment_fmt),
            (re.compile(r"\{[^}]*\}"), comment_fmt),
            # Strings (com aspas duplicadas "" dentro da string).
            (re.compile(r'"(?:[^"\n]|"")*"'), fmt(palette["string"])),
            # Booleanos.
            (re.compile(r"\b(verdadeiro|falso)\b", re.IGNORECASE), fmt(palette["boolean"], bold=True)),
            # Palavras-chave.
            (re.compile(rf"\b({_KEYWORDS})\b", re.IGNORECASE), fmt(palette["keyword"], bold=True)),
            # Tipos.
            (re.compile(rf"\b({_TYPES})\b", re.IGNORECASE), fmt(palette["type"], bold=True)),
            # Funções embutidas.
            (re.compile(rf"\b({_BUILTINS})\b", re.IGNORECASE), fmt(palette["builtin"])),
            # Operadores lógicos por extenso.
            (re.compile(rf"\b({_OPERATOR_WORDS})\b", re.IGNORECASE), fmt(palette["operator"])),
            # Números.
            (re.compile(r"\b\d+(\.\d+)?\b"), fmt(palette["number"])),
            # Operadores e delimitadores.
            (
                re.compile(r"<-|<>|<=|>=|\.\.|[+\-*/%=<>\[\](),:;]"),
                fmt(palette["operator"]),
            ),
        ]

    def apply_theme(self, theme: str) -> None:
        self._palette = _make_palette(theme)
        self._build_rules()
        self.rehighlight()

    def palette(self) -> dict:
        return self._palette

    def highlightBlock(self, text: str) -> None:  # noqa: N802 (API Qt)
        for pattern, char_format in self._rules:
            for match in pattern.finditer(text):
                self.setFormat(match.start(), match.end() - match.start(), char_format)


# ---------------------------------------------------------------------------
# Margem de números de linha
# ---------------------------------------------------------------------------

class LineNumberArea(QWidget):
    """Margem lateral com números de linha, breakpoints e seta de execução."""

    def __init__(self, editor: "CodeEditor") -> None:
        super().__init__(editor)
        self._editor = editor

    def sizeHint(self) -> QSize:  # noqa: N802 (API Qt)
        return QSize(self._editor.line_number_area_width(), 0)

    def paintEvent(self, event) -> None:  # noqa: N802 (API Qt)
        self._editor.line_number_area_paint_event(event)


# ---------------------------------------------------------------------------
# Editor
# ---------------------------------------------------------------------------

class CodeEditor(QPlainTextEdit):
    """Editor de pseudocódigo."""

    breakpoints_changed = Signal()
    cursor_info_changed = Signal(int, int)  # linha, coluna
    status_message = Signal(str)

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)

        self._theme = "dark"
        self._tab_width = 4
        self._tab_spaces = True
        self._show_line_numbers = True
        self._execution_line: Optional[int] = None
        self._breakpoints: set[int] = set()
        self._bracket_match: Optional[tuple[int, int]] = None
        self._palette = _make_palette(self._theme)

        self._line_number_area = LineNumberArea(self)
        self._highlighter = PseudoHighlighter(self.document())

        self.setLineWrapMode(QPlainTextEdit.NoWrap)
        self.setCursorWidth(2)

        self.blockCountChanged.connect(self._update_line_number_area_width)
        self.updateRequest.connect(self._update_line_number_area)
        self.cursorPositionChanged.connect(self._on_cursor_changed)

        self._update_line_number_area_width()
        self._apply_theme(self._theme)

    # ------------------------------------------------------------- tema
    def _apply_theme(self, theme: str) -> None:
        self._palette = _make_palette(theme)
        self._highlighter.apply_theme(theme)
        self._update_extra_selections()
        self._line_number_area.update()

    def apply_theme(self, theme: str) -> None:
        self._theme = theme
        self._apply_theme(theme)

    # ------------------------------------------------------------- fonte
    def set_editor_font(self, family: str, size: int) -> None:
        font = QFont(family, size)
        font.setStyleHint(QFont.Monospace)
        self.setFont(font)
        self._update_tab_stop()
        self._update_line_number_area_width()

    def _update_tab_stop(self) -> None:
        metrics = QFontMetrics(self.font())
        self.setTabStopDistance(metrics.horizontalAdvance(" ") * self._tab_width)

    def set_tab_width(self, width: int) -> None:
        self._tab_width = max(1, width)
        self._update_tab_stop()

    def set_tab_spaces(self, use_spaces: bool) -> None:
        self._tab_spaces = use_spaces

    def set_show_line_numbers(self, visible: bool) -> None:
        self._show_line_numbers = visible
        self._update_line_number_area_width()

    # ------------------------------------------------------- margem esq.
    def line_number_area_width(self) -> int:
        if not self._show_line_numbers:
            return 0
        digits = len(str(max(1, self.blockCount())))
        space = 8 + self.fontMetrics().horizontalAdvance("9") * digits
        return 18 + space  # 18px para o marcador de breakpoint/seta

    def _update_line_number_area_width(self, _: int = 0) -> None:
        self.setViewportMargins(self.line_number_area_width(), 0, 0, 0)

    def _update_line_number_area(self, rect: QRect, dy: int) -> None:
        if dy:
            self._line_number_area.scroll(0, dy)
        else:
            self._line_number_area.update(
                0, rect.y(), self._line_number_area.width(), rect.height()
            )
        if rect.contains(self.viewport().rect()):
            self._update_line_number_area_width()

    def resizeEvent(self, event) -> None:  # noqa: N802 (API Qt)
        super().resizeEvent(event)
        cr = self.contentsRect()
        self._line_number_area.setGeometry(
            QRect(cr.left(), cr.top(), self.line_number_area_width(), cr.height())
        )

    def line_number_area_paint_event(self, event) -> None:
        painter = QPainter(self._line_number_area)
        painter.fillRect(event.rect(), self._palette["gutter_bg"])

        block = self.firstVisibleBlock()
        block_number = block.blockNumber()
        top = round(self.blockBoundingGeometry(block).translated(self.contentOffset()).top())
        bottom = top + round(self.blockBoundingRect(block).height())
        height = self.fontMetrics().height()

        painter.setFont(self.font())
        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                number = block_number + 1
                if number in self._breakpoints:
                    painter.setPen(Qt.NoPen)
                    painter.setBrush(QColor("#e51400"))
                    painter.drawEllipse(4, top + height // 2 - 5, 10, 10)
                if number == self._execution_line:
                    arrow_font = painter.font()
                    arrow_font.setBold(True)
                    painter.setFont(arrow_font)
                    painter.setPen(self._palette["execution_arrow"])
                    painter.drawText(2, top + self.fontMetrics().ascent(), "\u25b6")
                if number == self.textCursor().blockNumber() + 1:
                    painter.fillRect(
                        QRect(0, top, self._line_number_area.width(), height),
                        self._palette["gutter_current_bg"],
                    )
                painter.setPen(self._palette["gutter_text"])
                width = self._line_number_area.width() - 6
                painter.drawText(
                    QRect(18, top, max(0, width - 18), height),
                    Qt.AlignRight | Qt.AlignVCenter,
                    str(number),
                )
            block = block.next()
            top = bottom
            bottom = top + round(self.blockBoundingRect(block).height())
            block_number += 1

    # ------------------------------------------------ realce atual/execução
    def set_execution_line(self, line: int) -> None:
        self._execution_line = line
        block = self.document().findBlockByNumber(line - 1)
        if block.isValid():
            cursor = QTextCursor(block)
            self.setTextCursor(cursor)
            self.ensureCursorVisible()
        self._update_extra_selections()
        self._line_number_area.update()

    def clear_execution_line(self) -> None:
        self._execution_line = None
        self._update_extra_selections()
        self._line_number_area.update()

    def _update_extra_selections(self) -> None:
        selections = []

        current_line_number = self.textCursor().blockNumber() + 1
        if self._execution_line != current_line_number:
            current_selection = self._make_selection(
                self.textCursor(), self._palette["current_line"]
            )
            selections.append(current_selection)

        if self._execution_line is not None:
            block = self.document().findBlockByNumber(self._execution_line - 1)
            if block.isValid():
                selections.append(
                    self._make_selection(QTextCursor(block), self._palette["execution_line"])
                )

        if self._bracket_match is not None:
            for position in self._bracket_match:
                if position is None:
                    continue
                cursor = QTextCursor(self.document())
                cursor.setPosition(position)
                cursor.movePosition(QTextCursor.NextCharacter, QTextCursor.KeepAnchor)
                selections.append(self._make_selection(cursor, self._palette["bracket_match"]))

        self.setExtraSelections(selections)

    @staticmethod
    def _make_selection(cursor: QTextCursor, color: QColor):
        selection = QTextEdit.ExtraSelection()
        selection.format.setBackground(color)
        selection.format.setProperty(QTextFormat.FullWidthSelection, True)
        selection.cursor = cursor
        selection.cursor.clearSelection()
        return selection

    # -------------------------------------------------------- parênteses
    def _on_cursor_changed(self) -> None:
        self._bracket_match = self._find_bracket_pair()
        self._update_extra_selections()
        self._line_number_area.update()
        cursor = self.textCursor()
        self.cursor_info_changed.emit(cursor.blockNumber() + 1, cursor.columnNumber() + 1)

    def _find_bracket_pair(self) -> Optional[tuple[int, int]]:
        cursor = self.textCursor()
        if cursor.hasSelection():
            return None
        text = self.document().toPlainText()
        pairs = {"(": ")", "[": "]"}
        reversed_pairs = {")": "(", "]": "["}
        for position in (cursor.position() - 1, cursor.position()):
            if position < 0 or position >= len(text):
                continue
            char = text[position]
            if char in pairs:
                return self._scan_forward(text, position, char, pairs[char])
            if char in reversed_pairs:
                return self._scan_backward(text, position, char, reversed_pairs[char])
        return None

    @staticmethod
    def _scan_forward(text: str, pos: int, opening: str, closing: str) -> tuple[int, int]:
        depth = 1
        index = pos + 1
        while index < len(text):
            char = text[index]
            if char == opening:
                depth += 1
            elif char == closing:
                depth -= 1
                if depth == 0:
                    return (pos, index)
            index += 1
        return (pos, None)  # type: ignore[return-value]

    @staticmethod
    def _scan_backward(text: str, pos: int, closing: str, opening: str) -> tuple[int, int]:
        depth = 1
        index = pos - 1
        while index >= 0:
            char = text[index]
            if char == closing:
                depth += 1
            elif char == opening:
                depth -= 1
                if depth == 0:
                    return (index, pos)
            index -= 1
        return (None, pos)  # type: ignore[return-value]

    # --------------------------------------------------- breakpoints
    def toggle_breakpoint(self, line: Optional[int] = None) -> None:
        if line is None:
            line = self.textCursor().blockNumber() + 1
        if line in self._breakpoints:
            self._breakpoints.discard(line)
        else:
            self._breakpoints.add(line)
        self._line_number_area.update()
        self.breakpoints_changed.emit()

    def clear_breakpoints(self) -> None:
        self._breakpoints.clear()
        self._line_number_area.update()
        self.breakpoints_changed.emit()

    def get_breakpoint_lines(self) -> list[int]:
        return sorted(self._breakpoints)

    # ---------------------------------------------------- teclado/indentação
    def keyPressEvent(self, event) -> None:  # noqa: N802 (API Qt)
        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            self._auto_indent()
            return
        if event.key() == Qt.Key_Tab:
            self._handle_tab()
            return
        super().keyPressEvent(event)

    def _auto_indent(self) -> None:
        cursor = self.textCursor()
        block = cursor.block()
        text = block.text()
        indent = len(text) - len(text.lstrip(" \t"))
        stripped = text.strip().lower()

        increase = False
        if stripped.endswith(("entao", "faca", "senao", "outrocaso")):
            increase = True
        elif stripped in ("inicio", "escolha", "var", "algoritmo", "repita"):
            increase = True
        elif stripped.startswith("caso") or stripped.startswith("funcao") or stripped.startswith("procedimento"):
            increase = True

        cursor.insertText("\n")
        new_indent = indent + (self._tab_width if increase else 0)
        cursor.insertText(" " * new_indent)

    def _handle_tab(self) -> None:
        cursor = self.textCursor()
        if cursor.hasSelection():
            self._indent_selection()
            return
        if self._tab_spaces:
            current_column = cursor.columnNumber()
            to_next = self._tab_width - (current_column % self._tab_width)
            cursor.insertText(" " * to_next)
        else:
            cursor.insertText("\t")

    def _indent_selection(self) -> None:
        cursor = self.textCursor()
        start_block = cursor.selectionStart()
        end_block = cursor.selectionEnd()
        cursor.beginEditBlock()
        block = self.document().findBlock(start_block)
        while block.isValid() and block.position() <= end_block:
            block_cursor = QTextCursor(block)
            block_cursor.movePosition(QTextCursor.StartOfBlock)
            block_cursor.insertText(" " * self._tab_width)
            block = block.next()
        cursor.endEditBlock()

    def wheelEvent(self, event) -> None:  # noqa: N802 (API Qt)
        if event.modifiers() & Qt.ControlModifier:
            delta = event.angleDelta().y()
            if delta != 0:
                size = max(6, min(40, self.font().pointSize() + (1 if delta > 0 else -1)))
                self.set_editor_font(self.font().family(), size)
                self.status_message.emit(f"Fonte: {size}pt")
                event.accept()
                return
        super().wheelEvent(event)

    def zoom_in(self) -> None:
        size = min(40, self.font().pointSize() + 1)
        self.set_editor_font(self.font().family(), size)

    def zoom_out(self) -> None:
        size = max(6, self.font().pointSize() - 1)
        self.set_editor_font(self.font().family(), size)

    # ------------------------------------------------------ menu contexto
    def createStandardContextMenu(self) -> QMenu:  # noqa: N802 (API Qt)
        menu = super().createStandardContextMenu()
        menu.addSeparator()
        toggle_action = menu.addAction("Alternar breakpoint (F8)")
        toggle_action.triggered.connect(lambda: self.toggle_breakpoint())
        return menu


# ---------------------------------------------------------------------------
# Localizar / substituir
# ---------------------------------------------------------------------------

class FindReplaceDialog(QDialog):
    """Diálogo de localizar e substituir texto no editor."""

    def __init__(self, editor: CodeEditor, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._editor = editor
        self.setWindowTitle("Localizar e substituir")
        self.setMinimumWidth(420)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Localizar:"))

        self._find_edit = QLineEdit()
        layout.addWidget(self._find_edit)

        self._replace_edit = QLineEdit()
        replace_label = QLabel("Substituir por:")
        layout.addWidget(replace_label)
        layout.addWidget(self._replace_edit)
        self._replace_edit.hide()
        replace_label.hide()

        options = QHBoxLayout()
        self._case_check = QCheckBox("Diferenciar maiúsculas/minúsculas")
        self._whole_check = QCheckBox("Palavra inteira")
        options.addWidget(self._case_check)
        options.addWidget(self._whole_check)
        layout.addLayout(options)

        self._replace_enabled = False
        buttons = QHBoxLayout()
        self._find_next_button = QPushButton("Localizar próximo")
        self._replace_button = QPushButton("Substituir")
        self._replace_all_button = QPushButton("Substituir tudo")
        close_button = QPushButton("Fechar")

        self._find_next_button.clicked.connect(self.find_next)
        self._replace_button.clicked.connect(self.replace_one)
        self._replace_all_button.clicked.connect(self.replace_all)
        close_button.clicked.connect(self.close)

        buttons.addWidget(self._find_next_button)
        buttons.addWidget(self._replace_button)
        buttons.addWidget(self._replace_all_button)
        buttons.addStretch(1)
        buttons.addWidget(close_button)
        layout.addLayout(buttons)

        self._find_edit.returnPressed.connect(self.find_next)

    def set_replace_mode(self, enabled: bool) -> None:
        self._replace_enabled = enabled
        self._replace_edit.setVisible(enabled)
        self._replace_edit.setEnabled(enabled)
        self._replace_button.setEnabled(enabled)
        self._replace_all_button.setEnabled(enabled)

    def set_find_text(self, text: str) -> None:
        self._find_edit.setText(text)
        self._find_edit.selectAll()

    def _flags(self) -> QTextDocument.FindFlags:
        flags = QTextDocument.FindFlags(0)
        if self._case_check.isChecked():
            flags |= QTextDocument.FindCaseSensitively
        if self._whole_check.isChecked():
            flags |= QTextDocument.FindWholeWords
        return flags

    def find_next(self) -> bool:
        text = self._find_edit.text()
        if not text:
            return False
        cursor = self._editor.textCursor()
        if cursor.hasSelection():
            cursor.setPosition(cursor.selectionEnd())
        else:
            cursor.movePosition(QTextCursor.Start)
        found = self._editor.document().find(text, cursor, self._flags())
        if found.isNull():
            found = self._editor.document().find(text, QTextCursor(self._editor.document()), self._flags())
        if not found.isNull():
            self._editor.setTextCursor(found)
            return True
        return False

    def replace_one(self) -> None:
        if not self._replace_enabled:
            return
        cursor = self._editor.textCursor()
        if cursor.hasSelection() and cursor.selectedText() == self._find_edit.text():
            cursor.insertText(self._replace_edit.text())
            self.find_next()
        else:
            if self.find_next():
                self.replace_one()

    def replace_all(self) -> None:
        if not self._replace_enabled:
            return
        find = self._find_edit.text()
        replace = self._replace_edit.text()
        if not find:
            return
        cursor = QTextCursor(self._editor.document())
        cursor.setPosition(0)
        count = 0
        found = self._editor.document().find(find, cursor, self._flags())
        while not found.isNull():
            found.insertText(replace)
            count += 1
            found = self._editor.document().find(find, found, self._flags())
        self._editor.status_message.emit(f"Substituídas {count} ocorrência(s).")
