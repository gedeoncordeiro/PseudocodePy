"""Testes do interpretador: variáveis, atribuição, entrada/saída e erros."""

import pytest

from app.interpreter.errors import SemanticError, InputError, ExecutionError
from tests.conftest import run, run_raw


def test_assignment_and_output():
    output = run(
        'algoritmo "A"\nvar\n x: inteiro\ninicio\n'
        '   x <- 10\n   escreval("Valor: ", x)\nfimalgoritmo\n'
    )
    assert output == "Valor: 10\n"


def test_multiple_variables_on_one_line():
    output = run(
        'algoritmo "A"\nvar\n a, b: inteiro\ninicio\n'
        '   a <- 1\n   b <- 2\n   escreval(a + b)\nfimalgoritmo\n'
    )
    assert output == "3\n"


def test_leia_reads_input():
    output = run(
        'algoritmo "I"\nvar\n nome: caractere\n idade: inteiro\ninicio\n'
        '   escreva("Nome: ")\n   leia(nome)\n'
        '   escreva("Idade: ")\n   leia(idade)\n'
        '   escreval(nome, " tem ", idade)\nfimalgoritmo\n',
        inputs=["Maria", "25"],
    )
    assert output == "Nome: Idade: Maria tem 25\n"


def test_leia_converts_integer_and_real():
    output = run(
        'algoritmo "C"\nvar\n i: inteiro\n r: real\ninicio\n'
        '   leia(i)\n   leia(r)\n   escreval(i, " / ", r)\nfimalgoritmo\n',
        inputs=["42", "3.14"],
    )
    assert output == "42 / 3.14\n"


def test_leia_accepts_integer_typed_as_float_string():
    output = run(
        'algoritmo "C"\nvar\n i: inteiro\ninicio\n   leia(i)\n   escreval(i)\nfimalgoritmo\n',
        inputs=["18.0"],
    )
    assert output == "18\n"


def test_leia_invalid_conversion_raises():
    with pytest.raises(InputError):
        run(
            'algoritmo "C"\nvar\n i: inteiro\ninicio\n   leia(i)\nfimalgoritmo\n',
            inputs=["abc"],
        )


def test_boolean_literal_handling():
    output = run(
        'algoritmo "B"\nvar\n a: logico\ninicio\n'
        '   a <- verdadeiro\n   escreval(a)\n   a <- falso\n   escreval(a)\nfimalgoritmo\n'
    )
    assert output == "verdadeiro\nfalso\n"


def test_leia_converts_logic_values():
    output = run(
        'algoritmo "L"\nvar\n a: logico\ninicio\n   leia(a)\n   escreval(a)\nfimalgoritmo\n',
        inputs=["V"],
    )
    assert output == "verdadeiro\n"


def test_undeclared_variable_raises():
    with pytest.raises(SemanticError) as exc_info:
        run(
            'algoritmo "E"\nvar\n x: inteiro\ninicio\n   y <- 1\nfimalgoritmo\n'
        )
    assert "não foi declarada" in str(exc_info.value)


def test_type_mismatch_raises():
    with pytest.raises(SemanticError):
        run(
            'algoritmo "E"\nvar\n x: inteiro\ninicio\n   x <- "texto"\nfimalgoritmo\n'
        )


def test_division_by_zero_raises():
    with pytest.raises(ExecutionError):
        run(
            'algoritmo "E"\nvar\n x: inteiro\ninicio\n   x <- 10 / 0\nfimalgoritmo\n'
        )


def test_escreva_does_not_add_newline():
    output = run(
        'algoritmo "N"\nvar\n x: inteiro\ninicio\n'
        '   escreva("a")\n   escreva("b")\n   escreval("c")\nfimalgoritmo\n'
    )
    assert output == "abc\n"


def test_string_concatenation_with_plus():
    output = run(
        'algoritmo "S"\nvar\n x: caractere\ninicio\n'
        '   x <- "Total: " + 10\n   escreval(x)\nfimalgoritmo\n'
    )
    assert output == "Total: 10\n"


def test_variables_panel_snapshot_hook():
    seen = []

    class Hook:
        def line_hit(self, node):
            pass

        def variable_changed(self):
            seen.append(True)

    program, io = run_raw(
        'algoritmo "H"\nvar\n x: inteiro\ninicio\n'
        '   x <- 1\n   x <- 2\nfimalgoritmo\n',
    )
    from app.interpreter.interpreter import Interpreter

    interpreter = Interpreter(program, io, hook=Hook())
    interpreter.run()
    assert interpreter.global_scope.snapshot()[0].value == 2
