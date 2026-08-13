"""Utilitários gerais: resolução de caminhos de recursos e leitura de QSS."""

from __future__ import annotations

import sys
from pathlib import Path


def project_root() -> Path:
    """Raiz do projeto (funciona também com executável PyInstaller)."""
    base = getattr(sys, "_MEIPASS", None)
    if base:
        return Path(base)
    return Path(__file__).resolve().parent.parent.parent


def resource_path(relative: str) -> Path:
    """Resolve um caminho relativo dentro da pasta de recursos do projeto."""
    return project_root() / relative


def resources_dir() -> Path:
    return resource_path("resources")


def examples_dir() -> Path:
    return resource_path("examples")


def icons_dir() -> Path:
    return resources_dir() / "icons"


def themes_dir() -> Path:
    return resources_dir() / "themes"


def load_qss(theme: str) -> str:
    """Carrega o conteúdo do arquivo de tema (QSS)."""
    path = themes_dir() / f"{theme}.qss"
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return ""


def icon_path(name: str) -> str:
    """Caminho de um ícone SVG pelo nome (sem extensão)."""
    return str(icons_dir() / f"{name}.svg")


def new_algorithm_template(title: str = "Novo Algoritmo") -> str:
    """Modelo de algoritmo para novos arquivos."""
    return (
        'algoritmo "' + title + '"\n'
        "\n"
        "var\n"
        "   // declare suas variáveis aqui\n"
        "\n"
        "inicio\n"
        "   // escreva seu código aqui\n"
        '   escreval("Olá, mundo!")\n'
        "\n"
        "fimalgoritmo\n"
    )
