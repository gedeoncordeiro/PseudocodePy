"""Testes de estruturas de controle: condicionais e repetições."""

from tests.conftest import run


def test_if_true_branch():
    output = run(
        'algoritmo "C"\nvar\n a: inteiro\ninicio\n'
        '   a <- 10\n   se a > 5 entao\n      escreval("maior")\n   fimse\n'
        'fimalgoritmo\n'
    )
    assert output == "maior\n"


def test_if_else_branches():
    output = run(
        'algoritmo "C"\nvar\n a: inteiro\ninicio\n'
        '   a <- 3\n   se a > 5 entao\n      escreval("maior")\n'
        '   senao\n      escreval("menor")\n   fimse\nfimalgoritmo\n'
    )
    assert output == "menor\n"


def test_nested_if():
    output = run(
        'algoritmo "C"\nvar\n a: inteiro\ninicio\n'
        '   a <- 15\n'
        '   se a < 10 entao\n      escreval("baixo")\n'
        '   senao\n      se a < 20 entao\n         escreval("medio")\n'
        '      senao\n         escreval("alto")\n      fimse\n   fimse\n'
        'fimalgoritmo\n'
    )
    assert output == "medio\n"


def test_while_loop():
    output = run(
        'algoritmo "W"\nvar\n c: inteiro\ninicio\n'
        '   c <- 1\n   enquanto c <= 3 faca\n'
        '      escreval(c)\n      c <- c + 1\n   fimenquanto\nfimalgoritmo\n'
    )
    assert output == "1\n2\n3\n"


def test_while_zero_iterations():
    output = run(
        'algoritmo "W"\nvar\n c: inteiro\ninicio\n'
        '   c <- 10\n   enquanto c < 5 faca\n      c <- c + 1\n   fimenquanto\n'
        '   escreval(c)\nfimalgoritmo\n'
    )
    assert output == "10\n"


def test_for_loop_ascending():
    output = run(
        'algoritmo "F"\nvar\n i: inteiro\ninicio\n'
        '   para i de 1 ate 4 faca\n      escreval(i)\n   fimpara\nfimalgoritmo\n'
    )
    assert output == "1\n2\n3\n4\n"


def test_for_loop_descending_with_step():
    output = run(
        'algoritmo "F"\nvar\n i: inteiro\ninicio\n'
        '   para i de 5 ate 1 passo -1 faca\n      escreval(i)\n   fimpara\n'
        'fimalgoritmo\n'
    )
    assert output == "5\n4\n3\n2\n1\n"


def test_for_loop_with_step_2():
    output = run(
        'algoritmo "F"\nvar\n i: inteiro\ninicio\n'
        '   para i de 1 ate 6 passo 2 faca\n      escreval(i)\n   fimpara\n'
        'fimalgoritmo\n'
    )
    assert output == "1\n3\n5\n"


def test_repeat_loop_runs_at_least_once():
    output = run(
        'algoritmo "R"\nvar\n n: inteiro\ninicio\n'
        '   n <- 0\n   repita\n      n <- n + 1\n   ate n >= 3\n'
        '   escreval(n)\nfimalgoritmo\n'
    )
    assert output == "3\n"


def test_case_statement():
    output = run(
        'algoritmo "S"\nvar\n o: inteiro\ninicio\n'
        '   o <- 2\n   escolha o\n'
        '      caso 1\n         escreval("um")\n'
        '      caso 2\n         escreval("dois")\n'
        '      outrocaso\n         escreval("outro")\n'
        '   fimescolha\nfimalgoritmo\n'
    )
    assert output == "dois\n"


def test_case_default_branch():
    output = run(
        'algoritmo "S"\nvar\n o: inteiro\ninicio\n'
        '   o <- 9\n   escolha o\n'
        '      caso 1\n         escreval("um")\n'
        '      outrocaso\n         escreval("outro")\n'
        '   fimescolha\nfimalgoritmo\n'
    )
    assert output == "outro\n"


def test_case_with_range():
    output = run(
        'algoritmo "S"\nvar\n o: inteiro\ninicio\n'
        '   o <- 3\n   escolha o\n'
        '      caso 1..2\n         escreval("baixo")\n'
        '      caso 3..5\n         escreval("medio")\n'
        '   fimescolha\nfimalgoritmo\n'
    )
    assert output == "medio\n"
