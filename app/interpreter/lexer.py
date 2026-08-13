"""Lexer do PseudocodePy: transforma o código-fonte em uma lista de tokens."""

from __future__ import annotations

from app.interpreter.errors import LexError
from app.interpreter.tokens import (
    BOOLEAN_WORDS,
    RESERVED_WORDS,
    Token,
    TokenType,
)


class Lexer:
    """Analisador léxico do pseudocódigo.

    Reconhece identificadores, inteiros, reais, strings, operadores,
    delimitadores, palavras reservadas, booleanos e comentários.
    """

    def __init__(self, source: str) -> None:
        self.source = source
        self.pos = 0
        self.line = 1
        self.column = 1
        self.length = len(source)

    # ------------------------------------------------------------------ util
    def _peek(self, offset: int = 0) -> str:
        index = self.pos + offset
        if index < self.length:
            return self.source[index]
        return ""

    def _advance(self) -> str:
        char = self.source[self.pos]
        self.pos += 1
        if char == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return char

    def _error(self, message: str, hint: str | None = None) -> LexError:
        return LexError(message, self.line, self.column, hint=hint)

    # --------------------------------------------------------------- tokens
    def tokenize(self) -> list[Token]:
        tokens: list[Token] = []
        while True:
            token = self._next_token()
            tokens.append(token)
            if token.type == TokenType.EOF:
                break
        return tokens

    def _next_token(self) -> Token:
        char = self._peek()

        # Fim do arquivo.
        if char == "":
            return Token(TokenType.EOF, None, self.line, self.column)

        # Ignora espaços, tabs e retorno de carro.
        while char in (" ", "\t", "\r"):
            self._advance()
            char = self._peek()

        # Quebra de linha -> token NEWLINE.
        if char == "\n":
            start_line, start_col = self.line, self.column
            self._advance()
            return Token(TokenType.NEWLINE, "\n", start_line, start_col)

        # Comentário de linha: // ...
        if char == "/" and self._peek(1) == "/":
            while self._peek() not in ("", "\n"):
                self._advance()
            return self._next_token()

        # Comentário de bloco: { ... }
        if char == "{":
            self._skip_block_comment()
            return self._next_token()

        # String.
        if char == '"':
            return self._lex_string()

        # Número.
        if char.isdigit():
            return self._lex_number()

        # Identificador / palavra reservada.
        if char.isalpha() or char == "_":
            return self._lex_identifier()

        # Operadores e delimitadores.
        return self._lex_operator()

    def _skip_block_comment(self) -> None:
        start_line, start_col = self.line, self.column
        self._advance()  # {
        while True:
            char = self._peek()
            if char == "":
                raise LexError(
                    "Comentário de bloco não foi fechado.",
                    start_line,
                    start_col,
                    hint="Feche o comentário com '}'.",
                )
            if char == "}":
                self._advance()
                return
            self._advance()

    def _lex_string(self) -> Token:
        start_line, start_col = self.line, self.column
        self._advance()  # abre aspas
        value: list[str] = []
        while True:
            char = self._peek()
            if char == "":
                raise LexError(
                    "String não foi fechada.",
                    start_line,
                    start_col,
                    hint='Feche a string com aspas duplas, ex.: "Olá".',
                )
            if char == "\n":
                raise LexError(
                    "Uma string não pode conter quebra de linha.",
                    start_line,
                    start_col,
                )
            if char == '"':
                # Aspa dupla dentro da string (estilo VisualG: "").
                if self._peek(1) == '"':
                    self._advance()
                    self._advance()
                    value.append('"')
                    continue
                self._advance()
                break
            if char == "\\" and self._peek(1) == '"':
                self._advance()
                self._advance()
                value.append('"')
                continue
            value.append(self._advance())
        return Token(TokenType.STRING, "".join(value), start_line, start_col)

    def _lex_number(self) -> Token:
        start_line, start_col = self.line, self.column
        number = ""
        while self._peek().isdigit():
            number += self._advance()

        is_real = False
        # "1..5" (intervalo) não é um número real; "1.5" é.
        if self._peek() == "." and self._peek(1) == ".":
            pass  # intervalo de vetor/caso, deixa o '..' para o operador
        elif self._peek() == "." and self._peek(1).isdigit():
            is_real = True
            number += self._advance()  # '.'
            while self._peek().isdigit():
                number += self._advance()

        if is_real:
            return Token(TokenType.REAL, float(number), start_line, start_col)
        return Token(TokenType.INTEGER, int(number), start_line, start_col)

    def _lex_identifier(self) -> Token:
        start_line, start_col = self.line, self.column
        word = ""
        while self._peek() and (self._peek().isalnum() or self._peek() == "_"):
            word += self._advance()

        lowered = word.lower()
        if lowered in RESERVED_WORDS:
            return Token(TokenType.KEYWORD, lowered, start_line, start_col)
        if lowered in BOOLEAN_WORDS:
            return Token(TokenType.BOOLEAN, BOOLEAN_WORDS[lowered], start_line, start_col)
        return Token(TokenType.IDENTIFIER, word, start_line, start_col)

    def _lex_operator(self) -> Token:
        char = self._peek()
        start_line, start_col = self.line, self.column

        two = self.source[self.pos : self.pos + 2]
        if two == "<-":
            self._advance()
            self._advance()
            return Token(TokenType.ASSIGN, "<-", start_line, start_col)
        if two == "<>":
            self._advance()
            self._advance()
            return Token(TokenType.NEQ, "<>", start_line, start_col)
        if two == "<=":
            self._advance()
            self._advance()
            return Token(TokenType.LE, "<=", start_line, start_col)
        if two == ">=":
            self._advance()
            self._advance()
            return Token(TokenType.GE, ">=", start_line, start_col)
        if two == "..":
            self._advance()
            self._advance()
            return Token(TokenType.DOTDOT, "..", start_line, start_col)

        if char == "<":
            self._advance()
            return Token(TokenType.LT, "<", start_line, start_col)
        if char == ">":
            self._advance()
            return Token(TokenType.GT, ">", start_line, start_col)
        if char == "=":
            self._advance()
            return Token(TokenType.EQ, "=", start_line, start_col)
        if char == "+":
            self._advance()
            return Token(TokenType.PLUS, "+", start_line, start_col)
        if char == "-":
            self._advance()
            return Token(TokenType.MINUS, "-", start_line, start_col)
        if char == "*":
            self._advance()
            return Token(TokenType.STAR, "*", start_line, start_col)
        if char == "/":
            self._advance()
            return Token(TokenType.SLASH, "/", start_line, start_col)
        if char == "%":
            self._advance()
            return Token(TokenType.PERCENT, "%", start_line, start_col)
        if char == "(":
            self._advance()
            return Token(TokenType.LPAREN, "(", start_line, start_col)
        if char == ")":
            self._advance()
            return Token(TokenType.RPAREN, ")", start_line, start_col)
        if char == "[":
            self._advance()
            return Token(TokenType.LBRACKET, "[", start_line, start_col)
        if char == "]":
            self._advance()
            return Token(TokenType.RBRACKET, "]", start_line, start_col)
        if char == ",":
            self._advance()
            return Token(TokenType.COMMA, ",", start_line, start_col)
        if char == ":":
            self._advance()
            return Token(TokenType.COLON, ":", start_line, start_col)
        if char == ";":
            self._advance()
            return Token(TokenType.SEMICOLON, ";", start_line, start_col)

        raise self._error(f"Caractere inesperado: '{char}'.")
