"""Definição dos tipos de token e da classe Token usada pelo lexer e parser."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
from typing import Any


class TokenType(Enum):
    """Todos os tipos de token reconhecidos pelo PseudocodePy."""

    IDENTIFIER = auto()
    INTEGER = auto()
    REAL = auto()
    STRING = auto()
    BOOLEAN = auto()
    KEYWORD = auto()

    ASSIGN = auto()      # <-
    PLUS = auto()        # +
    MINUS = auto()       # -
    STAR = auto()        # *
    SLASH = auto()       # /
    PERCENT = auto()     # %
    EQ = auto()          # =
    NEQ = auto()         # <>
    LT = auto()          # <
    GT = auto()          # >
    LE = auto()          # <=
    GE = auto()          # >=

    LPAREN = auto()
    RPAREN = auto()
    LBRACKET = auto()
    RBRACKET = auto()
    COMMA = auto()
    COLON = auto()
    SEMICOLON = auto()
    DOTDOT = auto()      # ..

    NEWLINE = auto()
    EOF = auto()


# Palavras reservadas da linguagem (comparadas sempre em minúsculas).
RESERVED_WORDS: frozenset[str] = frozenset({
    "algoritmo", "var", "inicio", "fimalgoritmo",
    "se", "entao", "senao", "fimse",
    "enquanto", "faca", "fimenquanto",
    "para", "de", "ate", "passo", "fimpara",
    "repita",
    "caso", "escolha", "outrocaso", "fimescolha",
    "funcao", "fimfuncao", "procedimento", "fimprocedimento", "retorne",
    "inteiro", "real", "caractere", "logico", "vetor",
    "escreva", "escreval", "leia",
    "e", "ou", "nao",
})

# Valores booleanos.
BOOLEAN_WORDS: dict[str, bool] = {
    "verdadeiro": True,
    "falso": False,
}

# Tipos primitivos.
TYPE_WORDS: frozenset[str] = frozenset({"inteiro", "real", "caractere", "logico"})


@dataclass
class Token:
    """Um único token produzido pelo lexer."""

    type: TokenType
    value: Any
    line: int
    column: int

    def __repr__(self) -> str:
        return f"Token({self.type.name}, {self.value!r}, {self.line}:{self.column})"
