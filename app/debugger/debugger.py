"""Controlador de depuração.

Este módulo é agnóstico de interface: usa ``threading.Event`` para pausar e
retomar a execução. O interpretador roda em uma thread própria e chama
``line_hit`` antes de cada instrução; aqui decidimos se devemos pausar
(breakpoint, modo passo ou pausa manual) ou interromper (botão Parar).

O callback ``on_pause`` é chamado (na thread do interpretador) para que a
interface possa destacar a linha atual e atualizar o painel de variáveis.
"""

from __future__ import annotations

import threading
from typing import Callable, Optional

from app.debugger.breakpoint import Breakpoint
from app.interpreter.errors import ExecutionStoppedError


class Debugger:
    """Gerencia breakpoints, pausa, passo e parada da execução."""

    def __init__(self) -> None:
        self.breakpoints: dict[int, Breakpoint] = {}
        self.current_line: Optional[int] = None
        self.step_mode = False
        self.pause_requested = False
        self._stop_event = threading.Event()
        self._continue_event = threading.Event()
        self._continue_event.set()
        self.on_pause: Optional[Callable[[int, str], None]] = None

    # ------------------------------------------------------ breakpoints
    def toggle_breakpoint(self, line: int) -> None:
        if line in self.breakpoints:
            del self.breakpoints[line]
        else:
            self.breakpoints[line] = Breakpoint(line)

    def add_breakpoint(self, line: int) -> None:
        self.breakpoints[line] = Breakpoint(line)

    def remove_breakpoint(self, line: int) -> None:
        self.breakpoints.pop(line, None)

    def clear_breakpoints(self) -> None:
        self.breakpoints.clear()

    # ----------------------------------------------------------- controle
    def request_stop(self) -> None:
        """Solicita a interrupção da execução (thread-safe)."""
        self._stop_event.set()
        self._continue_event.set()

    def pause(self) -> None:
        """Pausa a execução na próxima instrução."""
        self.pause_requested = True
        self._continue_event.set()

    def step(self) -> None:
        """Executa a próxima instrução e pausa novamente."""
        self.step_mode = True
        self.pause_requested = False
        self._continue_event.set()

    def continue_execution(self) -> None:
        """Continua até o próximo breakpoint/parada."""
        self.step_mode = False
        self.pause_requested = False
        self._continue_event.set()

    def reset(self) -> None:
        """Prepara o depurador para uma nova execução."""
        self._stop_event.clear()
        self._continue_event.set()
        self.step_mode = False
        self.pause_requested = False
        self.current_line = None

    # ------------------------------------------------------ chamado pelo
    # interpretador (na thread de execução) antes de cada instrução.
    def line_hit(self, node: object) -> None:
        self.current_line = node.line

        if self._stop_event.is_set():
            raise ExecutionStoppedError("Execução interrompida pelo usuário.")

        breakpoint = self.breakpoints.get(node.line)
        reason: Optional[str] = None
        if breakpoint is not None and breakpoint.enabled:
            reason = "breakpoint"
        elif self.step_mode:
            reason = "step"
        elif self.pause_requested:
            self.pause_requested = False
            reason = "pause"

        if reason is not None:
            self._continue_event.clear()
            if self.on_pause is not None:
                self.on_pause(node.line, reason)
            self._continue_event.wait()
