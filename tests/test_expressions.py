"""Testes de expressões: operadores, precedência e tipos."""

import pytest

from app.interpreter.errors import ExecutionError, SemanticError
from tests.conftest import run


def test_arithmetic_precedence():
    output = run(
        'algoritmo "E"\nvar\n r: real\ninicio\n'
        '   r <- 2 + 3 * 4\n   escreval(r)\nfimalgoritmo\n'
    )
    assert output == "14\n"


def test_parentheses_change_precedence():
    output = run(
        'algoritmo "E"\nvar\n r: real\ninicio\n'
        '   r <- (2 + 3) * 4\n   escreval(r)\nfimalgoritmo\n'
    )
    assert output == "20\n"


def test_division_returns_real():
    output = run(
        'algoritmo "E"\nvar\n r: real\ninicio\n'
        '   r <- 7 / 2\n   escreval(r)\nfimalgoritmo\n'
    )
    assert output == "3.5\n"


def test_modulo_operator():
    output = run(
        'algoritmo "E"\nvar\n r: inteiro\ninicio\n'
        '   r <- 10 % 3\n   escreval(r)\nfimalgoritmo\n'
    )
    assert output == "1\n"


def test_unary_minus():
    output = run(
        'algoritmo "E"\nvar\n r: inteiro\ninicio\n'
        '   r <- -5 + 2\n   escreval(r)\nfimalgoritmo\n'
    )
    assert output == "-3\n"


def test_relational_operators():
    output = run(
        'algoritmo "E"\nvar\n a, b: inteiro\ninicio\n'
        '   a <- 3\n   b <- 5\n'
        '   escreval(a < b)\n   escreval(a > b)\n'
        '   escreval(a = b)\n   escreval(a <> b)\n'
        '   escreval(a <= 3)\n   escreval(b >= 5)\nfimalgoritmo\n'
    )
    assert output == (
        "verdadeiro\nfalso\nfalso\nverdadeiro\nverdadeiro\nverdadeiro\n"
    )


def test_logical_and_or_not():
    output = run(
        'algoritmo "E"\nvar\n a: logico\ninicio\n'
        '   a <- verdadeiro e falso\n   escreval(a)\n'
        '   a <- verdadeiro ou falso\n   escreval(a)\n'
        '   a <- nao verdadeiro\n   escreval(a)\nfimalgoritmo\n'
    )
    assert output == "falso\nverdadeiro\nfalso\n"


def test_logical_operator_precedence():
    output = run(
        'algoritmo "E"\nvar\n a: logico\ninicio\n'
        '   a <- verdadeiro ou falso e falso\n'
        '   escreval(a)\nfimalgoritmo\n'
    )
    # 'e' tem precedência sobre 'ou': verdadeiro ou (falso e falso) = verdadeiro
    assert output == "verdadeiro\n"


def test_combined_expression_with_condition():
    output = run(
        'algoritmo "E"\nvar\n nota: real\n aprovado: logico\ninicio\n'
        '   nota <- 8.5\n'
        '   aprovado <- nota >= 7 e nota <= 10\n'
        '   escreval(aprovado)\nfimalgoritmo\n'
    )
    assert output == "verdadeiro\n"


def test_logic_error_on_number_where_boolean_expected():
    with pytest.raises(ExecutionError):
        run(
            'algoritmo "E"\nvar\n a: logico\ninicio\n'
            '   a <- 5 e verdadeiro\nfimalgoritmo\n'
        )


def test_real_integer_arithmetic_mixed():
    output = run(
        'algoritmo "E"\nvar\n r: real\ninicio\n'
        '   r <- 10 + 0.5\n   escreval(r)\nfimalgoritmo\n'
    )
    assert output == "10.5\n"


def test_string_relational_comparison():
    output = run(
        'algoritmo "E"\nvar\n a: logico\ninicio\n'
        '   a <- "abc" < "abd"\n   escreval(a)\nfimalgoritmo\n'
    )
    assert output == "verdadeiro\n"


def test_incompatible_compare_raises():
    with pytest.raises(ExecutionError):
        run(
            'algoritmo "E"\nvar\n a: logico\ninicio\n'
            '   a <- 5 < "abc"\nfimalgoritmo\n'
        )
