"""Testes dos exemplos educacionais incluídos no projeto.

Cada exemplo deve executar com sucesso no interpretador.
"""

from pathlib import Path

import pytest

from app.utils.helpers import examples_dir
from tests.conftest import run

_INPUTS = {
    "03_entrada_saida.alg": ["Gedeon", "34"],
    "05_condicional.alg": ["17", "6.5"],
    "08_repita.alg": ["3", "5", "7"],
    "12_caso.alg": ["2"],
}


@pytest.mark.parametrize(
    "example",
    sorted(p.name for p in (examples_dir()).glob("*.alg")),
)
def test_example_runs(example):
    source = (examples_dir() / example).read_text(encoding="utf-8")
    inputs = _INPUTS.get(example, [])
    run(source, inputs=inputs)


def test_examples_dir_exists():
    assert examples_dir().exists()
    assert len(list(examples_dir().glob("*.alg"))) >= 11
