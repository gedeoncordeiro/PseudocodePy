"""Testes do lexer."""

import pytest

from app.interpreter.errors import LexError
from app.interpreter.lexer import Lexer
from app.interpreter.tokens import TokenType


def tokenize(source):
    return Lexer(source).tokenize()


def test_identifiers_numbers_and_assign():
    tokens = tokenize("idade <- 18")
    assert [t.type for t in tokens] == [
        TokenType.IDENTIFIER,
        TokenType.ASSIGN,
        TokenType.INTEGER,
        TokenType.EOF,
    ]
    assert tokens[0].value == "idade"
    assert tokens[2].value == 18


def test_real_and_integer_numbers():
    tokens = tokenize("a <- 1.5\nb <- 7")
    reals = [t for t in tokens if t.type == TokenType.REAL]
    ints = [t for t in tokens if t.type == TokenType.INTEGER]
    assert reals[0].value == 1.5
    assert ints[0].value == 7


def test_range_dotdot_not_confused_with_real():
    # "1..5" deve ser 1, '..', 5 (e não 1.0 . 5)
    tokens = tokenize("vetor[1..5]")
    types = [t.type for t in tokens]
    assert TokenType.DOTDOT in types
    assert TokenType.REAL not in types


def test_strings_with_escaped_quotes():
    tokens = tokenize('escreva("Olá ""mundo""")')
    string = [t for t in tokens if t.type == TokenType.STRING][0]
    assert string.value == 'Olá "mundo"'


def test_keywords_case_insensitive():
    tokens = tokenize("INICIO Inicio inicio")
    keywords = [t for t in tokens if t.type == TokenType.KEYWORD]
    assert len(keywords) == 3
    assert all(t.value == "inicio" for t in keywords)


def test_boolean_literals():
    tokens = tokenize("x <- verdadeiro\ny <- FALSO")
    booleans = [t for t in tokens if t.type == TokenType.BOOLEAN]
    assert booleans[0].value is True
    assert booleans[1].value is False


def test_operators_and_comments():
    tokens = tokenize("a <- 2 <> 3 // comentário\n// outro")
    types = [t.type for t in tokens]
    assert TokenType.NEQ in types
    assert TokenType.NEWLINE in types


def test_block_comment():
    tokens = tokenize("{ um comentário\n de bloco } x <- 1")
    identifiers = [t for t in tokens if t.type == TokenType.IDENTIFIER]
    assert identifiers[0].value == "x"


def test_invalid_character_raises():
    with pytest.raises(LexError):
        tokenize("x <- 1 #")


def test_unterminated_string_raises():
    with pytest.raises(LexError):
        tokenize('x <- "ab')


def test_line_and_column_numbers():
    tokens = tokenize("a <- 1\nb <- 2")
    token_b = [t for t in tokens if t.type == TokenType.IDENTIFIER and t.value == "b"][0]
    assert token_b.line == 2
