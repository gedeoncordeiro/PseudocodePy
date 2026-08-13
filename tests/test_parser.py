"""Testes do parser e da AST."""

import pytest

from app.interpreter import ast_nodes as ast
from app.interpreter.errors import ParseError
from tests.conftest import parse


def test_parse_program_structure():
    program = parse(
        'algoritmo "Teste"\n'
        "var\n"
        "   x: inteiro\n"
        "inicio\n"
        "   x <- 1\n"
        "fimalgoritmo\n"
    )
    assert program.name == "Teste"
    assert len(program.declarations) == 1
    assert isinstance(program.declarations[0], ast.VarDeclNode)
    assert isinstance(program.body[0], ast.AssignNode)


def test_parse_multiple_var_names():
    program = parse(
        "algoritmo \"M\"\nvar\n a, b, c: inteiro\ninicio\nfimalgoritmo\n"
    )
    decl = program.declarations[0]
    assert decl.names == ["a", "b", "c"]
    assert decl.type_node.base == "inteiro"


def test_parse_if_else():
    program = parse(
        'algoritmo "C"\nvar\n a: inteiro\ninicio\n'
        "   se a > 0 entao\n      a <- 1\n   senao\n      a <- 2\n   fimse\n"
        "fimalgoritmo\n"
    )
    node = program.body[0]
    assert isinstance(node, ast.IfNode)
    assert len(node.then_body) == 1
    assert len(node.else_body) == 1


def test_parse_while_and_for():
    program = parse(
        'algoritmo "L"\nvar\n i: inteiro\ninicio\n'
        "   enquanto i < 5 faca\n      i <- i + 1\n   fimenquanto\n"
        "   para i de 1 ate 10 faca\n      i <- i\n   fimpara\n"
        "fimalgoritmo\n"
    )
    assert isinstance(program.body[0], ast.WhileNode)
    assert isinstance(program.body[1], ast.ForNode)


def test_parse_repeat():
    program = parse(
        'algoritmo "R"\nvar\n n: inteiro\ninicio\n'
        "   repita\n      n <- n + 1\n   ate n > 0\n"
        "fimalgoritmo\n"
    )
    assert isinstance(program.body[0], ast.RepeatNode)


def test_parse_case():
    program = parse(
        'algoritmo "S"\nvar\n o: inteiro\ninicio\n'
        "   escolha o\n      caso 1\n         o <- 1\n"
        "      caso 2..5\n         o <- 2\n"
        "      outrocaso\n         o <- 0\n"
        "   fimescolha\n"
        "fimalgoritmo\n"
    )
    case_node = program.body[0]
    assert isinstance(case_node, ast.CaseNode)
    assert len(case_node.cases) == 2
    assert case_node.cases[1].end is not None
    assert case_node.default is not None


def test_parse_function_and_procedure():
    program = parse(
        'algoritmo "F"\n'
        "funcao dobro(n: inteiro): inteiro\ninicio\n   retorne n * 2\nfimfuncao\n"
        "procedimento ola()\ninicio\n   escreval(\"oi\")\nfimprocedimento\n"
        "inicio\n   escreval(dobro(2))\n   ola()\nfimalgoritmo\n"
    )
    funcs = [d for d in program.declarations if isinstance(d, ast.FuncDeclNode)]
    procs = [d for d in program.declarations if isinstance(d, ast.ProcDeclNode)]
    assert len(funcs) == 1
    assert len(procs) == 1
    assert funcs[0].return_type.base == "inteiro"
    assert isinstance(program.body[0].args[0], ast.CallNode)


def test_parse_array_declaration():
    program = parse(
        'algoritmo "A"\nvar\n v: vetor[1..5] de inteiro\n'
        " m: vetor[1..3,1..3] de real\ninicio\nfimalgoritmo\n"
    )
    first, second = program.declarations[0], program.declarations[1]
    assert first.type_node.array_dims == [(1, 5)]
    assert second.type_node.array_dims == [(1, 3), (1, 3)]


def test_expression_precedence_builds_correct_tree():
    program = parse(
        'algoritmo "E"\nvar\n r: real\ninicio\n   r <- 2 + 3 * 4\nfimalgoritmo\n'
    )
    expr = program.body[0].expr
    assert isinstance(expr, ast.BinaryOpNode)
    assert expr.op == "+"
    assert isinstance(expr.right, ast.BinaryOpNode)
    assert expr.right.op == "*"


def test_parse_requires_algoritmo_keyword():
    with pytest.raises(ParseError):
        parse("var\n x: inteiro\ninicio\nfimalgoritmo\n")


def test_parse_missing_fimse_raises():
    with pytest.raises(ParseError):
        parse(
            'algoritmo "E"\nvar\n a: inteiro\ninicio\n'
            "   se a > 0 entao\n      a <- 1\nfimalgoritmo\n"
        )
