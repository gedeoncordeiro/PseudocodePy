"""Ambiente de execução: células de variáveis e escopos.

Os escopos guardam :class:`Cell` (uma variável com tipo, dimensões de vetor e
valor). O acesso a nomes é insensível a maiúsculas/minúsculas, como no VisualG.
"""

from __future__ import annotations

from typing import Optional

from app.interpreter.errors import ExecutionError, SemanticError

DEFAULT_VALUES: dict[str, object] = {
    "inteiro": 0,
    "real": 0.0,
    "caractere": "",
    "logico": False,
}


def default_value(type_name: str) -> object:
    """Valor padrão de um tipo primitivo (0, 0.0, '', falso)."""
    return DEFAULT_VALUES[type_name]


def build_array_value(dims: list, base: str) -> object:
    """Constrói uma lista aninhada (vetor/matriz) preenchida com valores padrão."""
    if not dims:
        return default_value(base)
    start, end = dims[0]
    size = end - start + 1
    rest = dims[1:]
    if rest:
        return [build_array_value(rest, base) for _ in range(size)]
    return [default_value(base) for _ in range(size)]


def _array_to_str(value: object) -> str:
    if isinstance(value, list):
        return "[" + ", ".join(_array_to_str(v) for v in value) + "]"
    return str(value)


class Cell:
    """Uma variável em tempo de execução."""

    def __init__(
        self,
        name: str,
        type_name: str,
        array_dims: Optional[list] = None,
    ) -> None:
        self.name = name
        self.type_name = type_name
        self.array_dims = array_dims  # None ou lista de tuplas (inicio, fim)
        if array_dims:
            self.value = build_array_value(array_dims, type_name)
        else:
            self.value = default_value(type_name)

    @property
    def is_array(self) -> bool:
        return self.array_dims is not None

    def display_value(self) -> str:
        if self.array_dims:
            return _array_to_str(self.value)
        return str(self.value)


class Scope:
    """Escopo de variáveis com encadeamento (funções/procedimentos)."""

    def __init__(self, parent: Optional["Scope"] = None) -> None:
        self.parent = parent
        self._cells: dict[str, Cell] = {}

    def declare(self, cell: Cell) -> None:
        key = cell.name.lower()
        if key in self._cells:
            raise SemanticError(f"A variável '{cell.name}' já foi declarada.")
        self._cells[key] = cell

    def get_cell(self, name: str) -> Optional[Cell]:
        key = name.lower()
        scope: Optional[Scope] = self
        while scope is not None:
            cell = scope._cells.get(key)
            if cell is not None:
                return cell
            scope = scope.parent
        return None

    def is_declared(self, name: str) -> bool:
        return self.get_cell(name) is not None

    def snapshot(self) -> list:
        """Retorna todas as células visíveis (escopo atual e pais), sem duplicar."""
        cells: list = []
        seen: set = set()
        scope: Optional[Scope] = self
        while scope is not None:
            for cell in scope._cells.values():
                key = cell.name.lower()
                if key not in seen:
                    seen.add(key)
                    cells.append(cell)
            scope = scope.parent
        return cells


def _check_index(index: int, dim: tuple, line: Optional[int]) -> None:
    start, end = dim
    if index < start or index > end:
        raise ExecutionError(
            f"Índice {index} fora dos limites do vetor ({start}..{end}).",
            line,
            hint="Verifique o índice usado entre colchetes.",
        )


def get_array_element(array: object, indices: list, dims: list, line: Optional[int] = None) -> object:
    """Lê um elemento de vetor/matriz usando índices (base 1 ou base declarada)."""
    current = array
    for i, index in enumerate(indices):
        _check_index(index, dims[i], line)
        offset = index - dims[i][0]
        if i == len(indices) - 1:
            return current[offset]  # type: ignore[index]
        current = current[offset]  # type: ignore[index]
    return None


def set_array_element(
    array: object,
    indices: list,
    dims: list,
    value: object,
    line: Optional[int] = None,
) -> None:
    """Escreve um elemento de vetor/matriz usando índices (base declarada)."""
    current = array
    for i, index in enumerate(indices[:-1]):
        _check_index(index, dims[i], line)
        current = current[index - dims[i][0]]  # type: ignore[index]
    last = indices[-1]
    _check_index(last, dims[-1], line)
    current[last - dims[-1][0]] = value  # type: ignore[index]
