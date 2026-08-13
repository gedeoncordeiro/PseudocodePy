"""Testes de vetores, matrizes, funções e procedimentos."""

import pytest

from app.interpreter.errors import ExecutionError, SemanticError
from tests.conftest import run


# ------------------------------------------------------------- vetores
def test_vector_assignment_and_read():
    output = run(
        'algoritmo "V"\nvar\n v: vetor[1..3] de inteiro\ninicio\n'
        '   v[1] <- 10\n   v[2] <- 20\n   v[3] <- 30\n'
        '   escreval(v[1], " ", v[3])\nfimalgoritmo\n'
    )
    assert output == "10 30\n"


def test_vector_loop():
    output = run(
        'algoritmo "V"\nvar\n v: vetor[1..4] de inteiro\n i: inteiro\ninicio\n'
        '   para i de 1 ate 4 faca\n      v[i] <- i * 2\n   fimpara\n'
        '   para i de 1 ate 4 faca\n      escreval(v[i])\n   fimpara\n'
        'fimalgoritmo\n'
    )
    assert output == "2\n4\n6\n8\n"


def test_vector_out_of_bounds_raises():
    with pytest.raises(ExecutionError):
        run(
            'algoritmo "V"\nvar\n v: vetor[1..3] de inteiro\ninicio\n'
            '   v[9] <- 1\nfimalgoritmo\n'
        )


def test_vector_type_check():
    with pytest.raises(SemanticError):
        run(
            'algoritmo "V"\nvar\n v: vetor[1..3] de inteiro\ninicio\n'
            '   v[1] <- "texto"\nfimalgoritmo\n'
        )


def test_vector_default_values():
    output = run(
        'algoritmo "V"\nvar\n v: vetor[1..3] de inteiro\ninicio\n'
        '   escreval(v[1], " ", v[2], " ", v[3])\nfimalgoritmo\n'
    )
    assert output == "0 0 0\n"


def test_leia_into_vector_element():
    output = run(
        'algoritmo "V"\nvar\n v: vetor[1..2] de inteiro\ninicio\n'
        '   leia(v[1])\n   leia(v[2])\n'
        '   escreval(v[1] + v[2])\nfimalgoritmo\n',
        inputs=["7", "8"],
    )
    assert output == "15\n"


# ------------------------------------------------------------- matrizes
def test_matrix_assignment():
    output = run(
        'algoritmo "M"\nvar\n m: vetor[1..2,1..2] de inteiro\ninicio\n'
        '   m[1,1] <- 1\n   m[2,2] <- 9\n'
        '   escreval(m[1,1], " ", m[2,2])\nfimalgoritmo\n'
    )
    assert output == "1 9\n"


def test_matrix_nested_loop():
    output = run(
        'algoritmo "M"\nvar\n m: vetor[1..2,1..2] de inteiro\n l: inteiro\n c: inteiro\ninicio\n'
        '   para l de 1 ate 2 faca\n'
        '      para c de 1 ate 2 faca\n'
        '         m[l,c] <- l * 10 + c\n'
        '      fimpara\n'
        '   fimpara\n'
        '   escreval(m[2,1], " ", m[2,2])\nfimalgoritmo\n'
    )
    assert output == "21 22\n"


def test_matrix_wrong_index_count_raises():
    with pytest.raises(ExecutionError):
        run(
            'algoritmo "M"\nvar\n m: vetor[1..2,1..2] de inteiro\ninicio\n'
            '   m[1] <- 5\nfimalgoritmo\n'
        )


# ------------------------------------------------------ funções/procedimentos
def test_function_return():
    output = run(
        'algoritmo "F"\n'
        "funcao somar(a, b: inteiro): inteiro\ninicio\n   retorne a + b\nfimfuncao\n"
        "inicio\n   escreval(somar(3, 4))\nfimalgoritmo\n"
    )
    assert output == "7\n"


def test_function_after_fimalgoritmo():
    output = run(
        'algoritmo "F"\nvar\n x: inteiro\ninicio\n   x <- dobro(5)\n'
        "   escreval(x)\nfimalgoritmo\n"
        "funcao dobro(n: inteiro): inteiro\ninicio\n   retorne n * 2\nfimfuncao\n"
    )
    assert output == "10\n"


def test_procedure_call():
    output = run(
        'algoritmo "F"\n'
        'procedimento saudacao(nome: caractere)\ninicio\n'
        '   escreval("Olá, ", nome)\nfimprocedimento\n'
        'inicio\n   saudacao("Maria")\nfimalgoritmo\n'
    )
    assert output == "Olá, Maria\n"


def test_function_local_variables():
    output = run(
        'algoritmo "F"\n'
        "funcao fatorial(n: inteiro): inteiro\nvar\n i: inteiro\n r: inteiro\n"
        "inicio\n   r <- 1\n   para i de 2 ate n faca\n      r <- r * i\n   fimpara\n"
        "   retorne r\nfimfuncao\n"
        "inicio\n   escreval(fatorial(5))\nfimalgoritmo\n"
    )
    assert output == "120\n"


def test_unknown_function_raises():
    with pytest.raises(SemanticError):
        run(
            'algoritmo "F"\nvar\n x: inteiro\ninicio\n   x <- inexistente(1)\nfimalgoritmo\n'
        )


def test_wrong_argument_count_raises():
    with pytest.raises(ExecutionError):
        run(
            'algoritmo "F"\n'
            "funcao somar(a, b: inteiro): inteiro\ninicio\n   retorne a + b\nfimfuncao\n"
            "inicio\n   escreval(somar(1))\nfimalgoritmo\n"
        )


def test_function_without_return_raises():
    with pytest.raises(ExecutionError):
        run(
            'algoritmo "F"\n'
            "funcao sem_retorno(n: inteiro): inteiro\ninicio\n   n <- n + 1\nfimfuncao\n"
            "inicio\n   escreval(sem_retorno(1))\nfimalgoritmo\n"
        )
