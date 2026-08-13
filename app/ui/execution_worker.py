"""Trabalhador de execução: roda o interpretador em uma QThread.

O interpretador roda em uma thread separada para que a interface continue
responsiva. Sinais (Qt) transportam saída, pedidos de entrada, pausa e término
de volta para a thread principal.
"""

from __future__ import annotations

import threading

from PySide6.QtCore import QObject, Signal

from app.interpreter.errors import ExecutionStoppedError, PseudocodePyError
from app.interpreter.interpreter import Interpreter
from app.interpreter.lexer import Lexer
from app.interpreter.parser import Parser


class ConsoleIO:
    """Interface de entrada/saída usada pelo interpretador.

    ``read_line`` bloqueia em um ``threading.Event`` até que a interface gráfica
    chame :meth:`provide_input`. Assim a janela continua responsiva durante o
    ``leia()``.
    """

    def __init__(self, worker: "ExecutionWorker") -> None:
        self._worker = worker
        self._event = threading.Event()
        self._value = ""
        self._cancelled = False
        self._waiting = False

    def write(self, text: str) -> None:
        self._worker.output.emit(text)

    def read_line(self, prompt: str) -> str:
        self._event.clear()
        self._value = ""
        self._cancelled = False
        self._waiting = True
        self._worker.prompt.emit(prompt)
        self._event.wait()
        self._waiting = False
        if self._cancelled:
            raise ExecutionStoppedError("Execução interrompida durante a entrada.")
        return self._value

    def provide_input(self, value: str) -> None:
        self._value = value
        self._event.set()

    def cancel(self) -> None:
        self._cancelled = True
        self._event.set()


class ExecutionWorker(QObject):
    """Executa um algoritmo em uma QThread."""

    output = Signal(str)
    prompt = Signal(str)
    paused = Signal(int, str)      # linha, motivo
    finished = Signal(bool, str)   # sucesso, mensagem
    variables = Signal(list)       # [(nome, tipo, valor), ...]
    status = Signal(str)

    def __init__(self, source: str, debugger: object) -> None:
        super().__init__()
        self.source = source
        self.debugger = debugger
        self._io = ConsoleIO(self)
        self._interpreter: Interpreter | None = None
        self.debugger.on_pause = self._on_pause

    # --------------------------------------------------------- execução
    def run(self) -> None:
        try:
            tokens = Lexer(self.source).tokenize()
            program = Parser(tokens).parse()
            self._interpreter = Interpreter(program, self._io, hook=self)
            self.status.emit("Executando")
            self._interpreter.run()
            self.finished.emit(True, "Programa finalizado com sucesso.")
        except ExecutionStoppedError:
            self.finished.emit(False, "Execução interrompida pelo usuário.")
        except PseudocodePyError as error:
            self.finished.emit(False, error.format())
        except Exception as error:  # noqa: BLE001 - erro interno
            self.finished.emit(
                False,
                f"Erro interno inesperado: {type(error).__name__}: {error}",
            )

    # -------------------------------------------------- hook do interpretador
    def line_hit(self, node: object) -> None:
        self.debugger.line_hit(node)

    def variable_changed(self) -> None:
        self._emit_variables()

    def _emit_variables(self) -> None:
        if self._interpreter is None:
            return
        cells = self._interpreter.global_scope.snapshot()
        items = []
        for cell in cells:
            type_label = (
                f"vetor de {cell.type_name}" if cell.is_array else cell.type_name
            )
            items.append((cell.name, type_label, cell.display_value()))
        self.variables.emit(items)

    def _on_pause(self, line: int, reason: str) -> None:
        self.paused.emit(line, reason)
        self._emit_variables()

    # ------------------------------------------------------- controle externo
    def provide_input(self, value: str) -> None:
        self._io.provide_input(value)

    def request_stop(self) -> None:
        self.debugger.request_stop()
        self._io.cancel()
