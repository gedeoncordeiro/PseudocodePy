"""Sistema de erros amigável para estudantes.

Todas as exceções derivam de :class:`PseudocodePyError`, que já sabe se formatar
em texto em português com número da linha, coluna, tipo e dica.
"""

from __future__ import annotations

from typing import Optional


class PseudocodePyError(Exception):
    """Erro base do interpretador com mensagem amigável."""

    def __init__(
        self,
        message: str,
        line: Optional[int] = None,
        column: Optional[int] = None,
        kind: str = "Erro",
        hint: Optional[str] = None,
    ) -> None:
        self.message = message
        self.line = line
        self.column = column
        self.kind = kind
        self.hint = hint
        super().__init__(message)

    def format(self, include_hint: bool = True) -> str:
        """Formata o erro em texto legível, ex.: 'Erro de sintaxe - Linha 8 ...'."""
        parts: list[str] = []
        if self.kind:
            parts.append(self.kind)
        if self.line is not None:
            loc = f"Linha {self.line}"
            if self.column is not None:
                loc += f", coluna {self.column}"
            parts.append(loc)
        parts.append(self.message)
        text = " - ".join(parts)
        if include_hint and self.hint:
            text += f"\nDica: {self.hint}"
        return text

    def __str__(self) -> str:
        return self.format()


class LexError(PseudocodePyError):
    """Erro produzido pelo lexer (caracteres inválidos, strings não fechadas...)."""

    def __init__(
        self,
        message: str,
        line: Optional[int] = None,
        column: Optional[int] = None,
        hint: Optional[str] = None,
    ) -> None:
        super().__init__(message, line, column, kind="Erro de sintaxe", hint=hint)


class ParseError(PseudocodePyError):
    """Erro produzido pelo parser (estrutura inválida da linguagem)."""

    def __init__(
        self,
        message: str,
        line: Optional[int] = None,
        column: Optional[int] = None,
        hint: Optional[str] = None,
    ) -> None:
        super().__init__(message, line, column, kind="Erro de sintaxe", hint=hint)


class SemanticError(PseudocodePyError):
    """Erro semântico (variável não declarada, tipo incompatível...)."""

    def __init__(
        self,
        message: str,
        line: Optional[int] = None,
        column: Optional[int] = None,
        hint: Optional[str] = None,
    ) -> None:
        super().__init__(message, line, column, kind="Erro semântico", hint=hint)


class ExecutionError(PseudocodePyError):
    """Erro em tempo de execução (divisão por zero, índice fora dos limites...)."""

    def __init__(
        self,
        message: str,
        line: Optional[int] = None,
        column: Optional[int] = None,
        hint: Optional[str] = None,
    ) -> None:
        super().__init__(message, line, column, kind="Erro de execução", hint=hint)


class InputError(ExecutionError):
    """Erro ao converter a entrada digitada pelo usuário."""


class ExecutionStoppedError(Exception):
    """Exceção interna de controle de fluxo para interromper a execução.

    Não é exibida como erro: o controlador converte em mensagem de parada.
    """

    def __init__(self, message: str = "Execução interrompida.") -> None:
        self.message = message
        super().__init__(message)
