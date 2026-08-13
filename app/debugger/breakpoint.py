"""Definição de um breakpoint (ponto de parada)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class Breakpoint:
    """Ponto de parada em uma linha do editor.

    ``condition`` fica reservado para futuras condições (ex.: parar apenas se
    ``contador = 5``), mas por enquanto o breakpoint para sempre na linha.
    """

    line: int
    enabled: bool = True
    condition: Optional[str] = None

    def toggle(self) -> None:
        self.enabled = not self.enabled
