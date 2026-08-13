"""Fixtures e funções auxiliares compartilhadas pelos testes."""

from __future__ import annotations

import pytest

from app.interpreter.interpreter import Interpreter
from app.interpreter.lexer import Lexer
from app.interpreter.parser import Parser


class FakeIO:
    """IO de teste: coleta a saída e fornece entradas pré-definidas."""

    def __init__(self, inputs=None) -> None:
        self.inputs = list(inputs or [])
        self.output = ""
        self.prompts: list[str] = []

    def write(self, text: str) -> None:
        self.output += text

    def read_line(self, prompt: str) -> str:
        self.prompts.append(prompt)
        if not self.inputs:
            raise AssertionError("Nenhuma entrada fornecida para leia() no teste.")
        return self.inputs.pop(0)


def parse(source: str):
    """Faz a análise léxica e sintática do código-fonte."""
    tokens = Lexer(source).tokenize()
    return Parser(tokens).parse()


def run(source: str, inputs=None) -> str:
    """Executa o código e retorna a saída produzida."""
    program = parse(source)
    io = FakeIO(inputs)
    Interpreter(program, io).run()
    return io.output


def run_raw(source: str, inputs=None) -> tuple:
    """Executa e retorna (programa, FakeIO) para inspeção mais detalhada."""
    program = parse(source)
    io = FakeIO(inputs)
    Interpreter(program, io).run()
    return program, io


@pytest.fixture
def parser():
    def _parse(source: str):
        return parse(source)

    return _parse
