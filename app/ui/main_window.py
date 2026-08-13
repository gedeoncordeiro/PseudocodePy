"""Janela principal do PseudocodePy: menus, barra de ferramentas, editor,
console, painel de variáveis e barra de status.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from PySide6.QtCore import Qt, QThread
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import (
    QFileDialog,
    QInputDialog,
    QMainWindow,
    QMessageBox,
    QSplitter,
    QTabWidget,
)

from app.debugger.debugger import Debugger
from app.debugger.breakpoint import Breakpoint
from app.project.project import Project
from app.project.project_manager import ProjectManager
from app.ui.console import ConsoleWidget
from app.ui.documentation import DocumentationDialog
from app.ui.editor import CodeEditor, FindReplaceDialog
from app.ui.execution_worker import ExecutionWorker
from app.ui.project_panel import ProjectPanel
from app.ui.settings import SettingsDialog
from app.ui.variable_panel import VariablePanel
from app.utils.constants import APP_NAME, APP_VERSION, FILE_EXTENSION
from app.utils.helpers import (
    icon_path,
    load_qss,
    new_algorithm_template,
)
from app.utils.settings import AppSettings


class MainWindow(QMainWindow):
    """Janela principal do PseudocodePy."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(APP_NAME)

        self._app_settings = AppSettings()
        self._current_file: Optional[Path] = None
        self._dirty = False
        self._project: Optional[Project] = None
        self._execution_active = False

        self._thread: Optional[QThread] = None
        self._worker: Optional[ExecutionWorker] = None
        self._debugger = Debugger()

        self._find_dialog: Optional[FindReplaceDialog] = None
        self._documentation: Optional[DocumentationDialog] = None

        self._build_ui()
        self._build_menus()
        self._build_toolbar()
        self._build_status_bar()
        self._connect_signals()
        self._apply_settings()
        self.new_file()

    # ------------------------------------------------------------------ UI
    def _build_ui(self) -> None:
        self.resize(1080, 720)

        self._editor = CodeEditor()

        self._project_panel = ProjectPanel()

        left_splitter = QSplitter(Qt.Horizontal)
        left_splitter.addWidget(self._project_panel)
        left_splitter.addWidget(self._editor)
        left_splitter.setStretchFactor(1, 1)
        left_splitter.setSizes([240, 840])

        self._console = ConsoleWidget()
        self._variable_panel = VariablePanel()

        bottom_tabs = QTabWidget()
        bottom_tabs.addTab(self._console, "Console")
        bottom_tabs.addTab(self._variable_panel, "Variáveis")
        bottom_tabs.setMinimumHeight(160)

        main_splitter = QSplitter(Qt.Vertical)
        main_splitter.addWidget(left_splitter)
        main_splitter.addWidget(bottom_tabs)
        main_splitter.setStretchFactor(0, 1)
        main_splitter.setSizes([520, 200])

        self.setCentralWidget(main_splitter)

    def _build_menus(self) -> None:
        menu_bar = self.menuBar()

        # ------------------------------------------------------- Arquivo
        file_menu = menu_bar.addMenu("&Arquivo")
        self._act_new = self._add_action(
            file_menu, "&Novo", self.new_file, QKeySequence.New, "novo"
        )
        self._act_open = self._add_action(
            file_menu, "&Abrir...", self.open_file, QKeySequence.Open, "abrir"
        )
        self._act_save = self._add_action(
            file_menu, "&Salvar", self.save_file, QKeySequence.Save, "salvar"
        )
        self._act_save_as = self._add_action(
            file_menu, "Salvar &como...", self.save_file_as,
            QKeySequence("Ctrl+Shift+S"), "salvar",
        )
        file_menu.addSeparator()
        self._act_new_project = self._add_action(
            file_menu, "Novo &projeto...", self.new_project, None, "arquivo"
        )
        self._act_open_project = self._add_action(
            file_menu, "&Abrir projeto...", self.open_project, None, "arquivo"
        )
        file_menu.addSeparator()
        file_menu.addAction("&Sair", self.close)

        # ------------------------------------------------------- Editar
        edit_menu = menu_bar.addMenu("&Editar")
        self._add_editor_action(edit_menu, "&Desfazer", self._editor.undo, QKeySequence.Undo)
        self._add_editor_action(edit_menu, "&Refazer", self._editor.redo, QKeySequence.Redo)
        edit_menu.addSeparator()
        self._add_editor_action(edit_menu, "&Recortar", self._editor.cut, QKeySequence.Cut)
        self._add_editor_action(edit_menu, "C&opiar", self._editor.copy, QKeySequence.Copy)
        self._add_editor_action(edit_menu, "&Colar", self._editor.paste, QKeySequence.Paste)
        edit_menu.addSeparator()
        self._act_find = self._add_action(
            edit_menu, "&Localizar...", self.show_find, QKeySequence.Find, "buscar"
        )
        self._act_replace = self._add_action(
            edit_menu, "&Substituir...", self.show_replace, QKeySequence.Replace, "buscar"
        )
        self._act_goto = self._add_action(
            edit_menu, "&Ir para linha...", self.go_to_line, QKeySequence("Ctrl+G"), "buscar"
        )
        edit_menu.addSeparator()
        self._add_editor_action(edit_menu, "Selecionar &tudo", self._editor.selectAll, QKeySequence.SelectAll)

        # ------------------------------------------------------- Executar
        run_menu = menu_bar.addMenu("&Executar")
        self._act_run = self._add_action(
            run_menu, "&Executar (F9)", self.run_program, QKeySequence("F9"), "executar"
        )
        self._act_stop = self._add_action(
            run_menu, "&Parar (Shift+F5)", self.stop_program, QKeySequence("Shift+F5"), "parar"
        )
        run_menu.addSeparator()
        run_menu.addAction("&Limpar console", self._console.clear)

        # ------------------------------------------------------- Depurar
        debug_menu = menu_bar.addMenu("&Depurar")
        self._act_debug = self._add_action(
            debug_menu, "&Depurar (F5)", self.debug_program, QKeySequence("F5"), "depurar"
        )
        self._act_continue = self._add_action(
            debug_menu, "C&ontinuar (F5)", self.continue_execution, None, "executar"
        )
        self._act_step = self._add_action(
            debug_menu, "&Passo a passo (F10)", self.step_over, QKeySequence("F10"), "passo"
        )
        debug_menu.addSeparator()
        self._act_toggle_breakpoint = self._add_action(
            debug_menu, "Alternar &breakpoint (F8)", self.toggle_breakpoint, QKeySequence("F8"), "arquivo"
        )
        self._act_clear_breakpoints = self._add_action(
            debug_menu, "&Limpar breakpoints", self.clear_breakpoints, None, "arquivo"
        )

        # ------------------------------------------------------- Exibir
        view_menu = menu_bar.addMenu("E&xibir")
        self._act_dark = self._add_action(
            view_menu, "Tema &escuro", lambda: self.change_theme("dark"), None, "arquivo"
        )
        self._act_light = self._add_action(
            view_menu, "Tema &claro", lambda: self.change_theme("light"), None, "arquivo"
        )
        view_menu.addSeparator()
        self._add_action(view_menu, "Fonte &maior (Ctrl++)", self._editor.zoom_in, QKeySequence("Ctrl++"), "arquivo")
        self._add_action(view_menu, "Fonte &menor (Ctrl+-)", self._editor.zoom_out, QKeySequence("Ctrl+-"), "arquivo")
        view_menu.addSeparator()
        self._act_settings = self._add_action(
            view_menu, "&Configurações...", self.show_settings, QKeySequence("Ctrl+,"), "configuracoes"
        )

        # ------------------------------------------------------- Ajuda
        help_menu = menu_bar.addMenu("A&juda")
        self._act_help = self._add_action(
            help_menu, "&Documentação (F1)", self.show_documentation, QKeySequence("F1"), "ajuda"
        )
        help_menu.addAction("&Sobre", self.show_about)

    def _build_toolbar(self) -> None:
        toolbar = self.addToolBar("Principal")
        toolbar.setMovable(False)
        toolbar.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)

        def tool(action: QAction) -> QAction:
            toolbar.addAction(action)
            return action

        tool(self._act_new)
        tool(self._act_open)
        tool(self._act_save)
        toolbar.addSeparator()
        tool(self._act_run)
        tool(self._act_step)
        tool(self._act_stop)
        toolbar.addSeparator()
        tool(self._act_debug)
        tool(self._act_settings)
        tool(self._act_help)

    def _build_status_bar(self) -> None:
        from PySide6.QtWidgets import QLabel

        self._status_label = QLabel("Pronto")
        self._position_label = QLabel("Linha: 1 | Coluna: 1")
        self._exec_state_label = QLabel("Estado: Pronto")

        self.statusBar().addWidget(self._status_label, 1)
        self.statusBar().addPermanentWidget(self._position_label)
        self.statusBar().addPermanentWidget(self._exec_state_label)

    # ------------------------------------------------------- helpers de UI
    @staticmethod
    def _add_action(
        menu,
        text: str,
        handler,
        shortcut=None,
        icon: Optional[str] = None,
    ) -> QAction:
        from PySide6.QtGui import QIcon

        action = QAction(text, menu)
        if shortcut is not None:
            action.setShortcut(shortcut)
        if icon is not None:
            action.setIcon(QIcon(icon_path(icon)))
        action.triggered.connect(handler)
        menu.addAction(action)
        return action

    @staticmethod
    def _add_editor_action(menu, text: str, handler, shortcut=None) -> QAction:
        action = QAction(text, menu)
        if shortcut is not None:
            action.setShortcut(shortcut)
        action.triggered.connect(handler)
        menu.addAction(action)
        return action

    def _connect_signals(self) -> None:
        self._editor.cursor_info_changed.connect(self._on_cursor_info)
        self._editor.status_message.connect(self._status_label.setText)
        self._editor.breakpoints_changed.connect(self._sync_breakpoints)
        self._editor.document().modificationChanged.connect(self._on_modification)
        self._project_panel.file_activated.connect(self._open_path)
        self._project_panel.open_file_requested.connect(self.open_file)
        self._console.input_submitted.connect(self._on_input_submitted)

    def _on_cursor_info(self, line: int, column: int) -> None:
        self._position_label.setText(f"Linha: {line} | Coluna: {column}")

    def _on_modification(self, _modified: bool) -> None:
        self._update_title()

    # ------------------------------------------------------------- tema
    def _apply_settings(self) -> None:
        self.change_theme(self._app_settings.theme)
        self._editor.set_editor_font(
            self._app_settings.font_family, self._app_settings.font_size
        )
        self._editor.set_tab_width(self._app_settings.tab_width)
        self._editor.set_tab_spaces(self._app_settings.tab_spaces)
        self._editor.set_show_line_numbers(self._app_settings.show_line_numbers)

    def change_theme(self, theme: str) -> None:
        self._app_settings.theme = theme
        qss = load_qss(theme)
        if qss:
            self.setStyleSheet(qss)
        self._editor.apply_theme(theme)

    # ------------------------------------------------------- título/arquivo
    def _update_title(self) -> None:
        name = self._current_file.name if self._current_file else "Sem título"
        marker = " *" if self._dirty or self._editor.document().isModified() else ""
        self.setWindowTitle(f"{APP_NAME} - {name}{marker}")

    def _set_current_file(self, path: Optional[Path]) -> None:
        self._current_file = path
        self._editor.document().setModified(False)
        self._dirty = False
        self._update_title()

    def new_file(self) -> None:
        if not self._confirm_discard():
            return
        self._editor.setPlainText(new_algorithm_template("Novo Algoritmo"))
        self._set_current_file(None)
        self._status_label.setText("Novo arquivo criado.")

    # ------------------------------------------------------------- arquivos
    def open_file(self) -> None:
        if not self._confirm_discard():
            return
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Abrir algoritmo",
            str(self._current_file.parent if self._current_file else Path.home()),
            f"Algoritmos (*{FILE_EXTENSION});;Todos os arquivos (*)",
        )
        if path:
            self._open_path(path)

    def _open_path(self, path: str) -> None:
        if not self._confirm_discard():
            return
        file_path = Path(path)
        if not file_path.exists():
            QMessageBox.warning(self, APP_NAME, f"Arquivo não encontrado:\n{file_path}")
            return
        try:
            content = file_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            QMessageBox.critical(self, APP_NAME, f"Erro ao abrir o arquivo:\n{error}")
            return
        self._editor.setPlainText(content)
        self._set_current_file(file_path)
        self._editor.document().setModified(False)
        self._status_label.setText(f"Aberto: {file_path}")

    def save_file(self) -> bool:
        if self._current_file is None:
            return self.save_file_as()
        return self._write_file(self._current_file)

    def save_file_as(self) -> bool:
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Salvar algoritmo",
            str(self._current_file if self._current_file else Path.home() / "algoritmo.alg"),
            f"Algoritmos (*{FILE_EXTENSION})",
        )
        if not path:
            return False
        file_path = Path(path)
        if file_path.suffix.lower() != FILE_EXTENSION:
            file_path = file_path.with_suffix(FILE_EXTENSION)
        return self._write_file(file_path)

    def _write_file(self, path: Path) -> bool:
        try:
            path.write_text(self._editor.toPlainText(), encoding="utf-8")
        except OSError as error:
            QMessageBox.critical(self, APP_NAME, f"Erro ao salvar o arquivo:\n{error}")
            return False
        self._set_current_file(path)
        self._editor.document().setModified(False)
        self._status_label.setText(f"Salvo: {path}")
        return True

    def _confirm_discard(self) -> bool:
        if not (self._dirty or self._editor.document().isModified()):
            return True
        if not self._app_settings.confirm_close:
            return True
        answer = QMessageBox.question(
            self,
            APP_NAME,
            "O documento tem alterações não salvas. Descartar alterações?",
            QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel,
            QMessageBox.Save,
        )
        if answer == QMessageBox.Save:
            return self.save_file()
        return answer == QMessageBox.Discard

    def closeEvent(self, event) -> None:  # noqa: N802 (API Qt)
        if self._execution_active:
            self.stop_program()
        if not self._confirm_discard():
            event.ignore()
            return
        event.accept()

    # ------------------------------------------------------------ projeto
    def new_project(self) -> None:
        path = QFileDialog.getExistingDirectory(self, "Escolha a pasta do novo projeto")
        if not path:
            return
        root = Path(path)
        name, ok = QInputDialog.getText(self, "Novo projeto", "Nome do projeto:", text=root.name)
        if not ok or not name.strip():
            return
        project = ProjectManager.create_project(root, name.strip())
        self._project = project
        self._project_panel.set_project(project)
        main_file = project.open_main()
        if main_file:
            self._open_project_file(main_file)
        self._status_label.setText(f"Projeto '{project.name}' criado.")

    def open_project(self) -> None:
        path = QFileDialog.getExistingDirectory(self, "Abrir projeto")
        if not path:
            return
        project = ProjectManager.open_project(Path(path))
        if project is None:
            QMessageBox.warning(self, APP_NAME, "Não foi possível abrir o projeto.")
            return
        self._project = project
        self._project_panel.set_project(project)
        main_file = project.open_main()
        if main_file:
            self._open_project_file(main_file)
        self._status_label.setText(f"Projeto aberto: {project.name}")

    def _open_project_file(self, path: Path) -> None:
        if not self._confirm_discard():
            return
        try:
            content = path.read_text(encoding="utf-8")
        except OSError:
            return
        self._editor.setPlainText(content)
        self._set_current_file(path)
        self._editor.document().setModified(False)

    # ----------------------------------------------------------- execução
    def run_program(self) -> None:
        self._start_execution(step_mode=False)

    def debug_program(self) -> None:
        self._start_execution(step_mode=True)

    def _start_execution(self, step_mode: bool) -> None:
        if self._execution_active:
            return

        self._debugger = Debugger()
        self._debugger.reset()
        self._debugger.step_mode = step_mode
        self._debugger.breakpoints = {
            line: Breakpoint(line)
            for line in self._editor.get_breakpoint_lines()
        }

        source = self._editor.toPlainText()

        self._thread = QThread(self)
        self._worker = ExecutionWorker(source, self._debugger)
        self._worker.moveToThread(self._thread)

        self._thread.started.connect(self._worker.run)
        self._worker.output.connect(self._console.append_output)
        self._worker.prompt.connect(self._console.request_input)
        self._worker.paused.connect(self._on_paused)
        self._worker.finished.connect(self._on_execution_finished)
        self._worker.variables.connect(self._variable_panel.update_variables)
        self._worker.status.connect(self._set_execution_status)

        self._worker.finished.connect(self._thread.quit)
        self._worker.finished.connect(self._worker.deleteLater)
        self._thread.finished.connect(self._thread.deleteLater)

        self._execution_active = True
        self._console.clear()
        self._console.finish_input()
        self._variable_panel.clear_panel()
        self._editor.clear_execution_line()
        self._console.append_message("Executando algoritmo...\n")
        self._thread.start()

    def _on_paused(self, line: int, _reason: str) -> None:
        self._editor.set_execution_line(line)
        self._set_execution_status("Pausado")

    def _on_execution_finished(self, success: bool, message: str) -> None:
        self._execution_active = False
        self._editor.clear_execution_line()
        self._console.finish_input()
        if success:
            self._console.append_success(message + "\n")
            self._set_execution_status("Finalizado")
        else:
            self._console.append_error(message + "\n")
            self._set_execution_status("Erro")
        self._status_label.setText(message)
        self._thread = None
        self._worker = None
        self._debugger.reset()

    def _set_execution_status(self, state: str) -> None:
        self._exec_state_label.setText(f"Estado: {state}")

    def step_over(self) -> None:
        if not self._execution_active:
            self._start_execution(step_mode=True)
        else:
            self._debugger.step()

    def continue_execution(self) -> None:
        if self._execution_active:
            self._debugger.continue_execution()

    def stop_program(self) -> None:
        if self._worker is not None:
            self._worker.request_stop()
        self._set_execution_status("Parando...")

    def _on_input_submitted(self, value: str) -> None:
        if self._worker is not None:
            self._worker.provide_input(value)

    # ------------------------------------------------------- breakpoints
    def toggle_breakpoint(self) -> None:
        self._editor.toggle_breakpoint()
        self._sync_breakpoints()

    def clear_breakpoints(self) -> None:
        self._editor.clear_breakpoints()
        self._sync_breakpoints()

    def _sync_breakpoints(self) -> None:
        self._debugger.breakpoints = {
            line: Breakpoint(line) for line in self._editor.get_breakpoint_lines()
        }

    # ------------------------------------------------------- buscar/editar
    def show_find(self) -> None:
        self._ensure_find_dialog()
        self._find_dialog.set_replace_mode(False)
        self._find_dialog.set_find_text(self._editor.textCursor().selectedText())
        self._find_dialog.show()
        self._find_dialog.raise_()
        self._find_dialog.activateWindow()

    def show_replace(self) -> None:
        self._ensure_find_dialog()
        self._find_dialog.set_replace_mode(True)
        self._find_dialog.set_find_text(self._editor.textCursor().selectedText())
        self._find_dialog.show()
        self._find_dialog.raise_()
        self._find_dialog.activateWindow()

    def _ensure_find_dialog(self) -> None:
        if self._find_dialog is None:
            self._find_dialog = FindReplaceDialog(self._editor, self)

    def go_to_line(self) -> None:
        line, ok = QInputDialog.getInt(
            self, "Ir para linha", "Número da linha:", 1, 1, 10**6
        )
        if not ok:
            return
        block = self._editor.document().findBlockByNumber(line - 1)
        if block.isValid():
            cursor = self._editor.textCursor()
            cursor.setPosition(block.position())
            self._editor.setTextCursor(cursor)
            self._editor.centerCursor()

    # ------------------------------------------------------------- ajuda
    def show_documentation(self) -> None:
        if self._documentation is None:
            self._documentation = DocumentationDialog(self)
        self._documentation.show()
        self._documentation.raise_()

    def show_settings(self) -> None:
        dialog = SettingsDialog(self._app_settings, self)
        if dialog.exec() == SettingsDialog.Accepted:
            self._apply_settings()

    def show_about(self) -> None:
        QMessageBox.about(
            self,
            f"Sobre o {APP_NAME}",
            f"<h2>{APP_NAME} {APP_VERSION}</h2>"
            "<p>IDE educacional de pseudocódigo em português, similar ao VisualG, "
            "desenvolvida por Gedeon Cordeiro utilizando Python e PySide6.</p>"
            "<p>Interpretador próprio (lexer, parser, AST e runtime), "
            "sem uso de exec()/eval().</p>"
            "<p>Compatível com Linux (Fedora, Ubuntu, Debian, Mint, Zorin).</p>",
        )
