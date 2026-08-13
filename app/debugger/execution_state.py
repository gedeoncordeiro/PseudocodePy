"""Estados de execução exibidos na barra de status."""

from __future__ import annotations

from enum import Enum


class ExecutionState(Enum):
    """Estado atual do processo de execução/depuração."""

    NOT_STARTED = "Pronto"
    RUNNING = "Executando"
    PAUSED = "Pausado"
    WAITING_INPUT = "Aguardando entrada"
    STOPPED = "Parado"
    FINISHED = "Finalizado"
    ERROR = "Erro"
