"""Criação e abertura de projetos PseudocodePy."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from app.project.project import Project
from app.utils.constants import PROJECT_STRUCTURE
from app.utils.helpers import new_algorithm_template

PROJECT_README = """\
# {name}

Projeto criado no PseudocodePy.

- principal.alg  -> algoritmo principal
- exemplos/      -> algoritmos de exemplo
- dados/         -> dados auxiliares

Abra este projeto no PseudocodePy: Arquivo -> Abrir projeto...
"""


class ProjectManager:
    """Responsável por criar, abrir e salvar projetos."""

    @staticmethod
    def create_project(root: Path, name: str) -> Project:
        """Cria a estrutura de um novo projeto na pasta ``root``."""
        root.mkdir(parents=True, exist_ok=True)
        project = Project(name=name, root=root)

        for folder in PROJECT_STRUCTURE:
            (root / folder).mkdir(exist_ok=True)

        (root / "principal.alg").write_text(
            new_algorithm_template(name), encoding="utf-8"
        )
        (root / "README.md").write_text(
            PROJECT_README.format(name=name), encoding="utf-8"
        )

        project.save()
        return project

    @staticmethod
    def open_project(root: Path) -> Optional[Project]:
        """Abre um projeto existente (ou cria um leve se não houver .pvg)."""
        project = Project.load(root)
        if project is not None:
            return project

        # Pasta sem projeto.pvg: cria um projeto implícito a partir da pasta.
        if root.exists() and root.is_dir():
            project = Project(name=root.name, root=root)
            project.save()
            return project
        return None
