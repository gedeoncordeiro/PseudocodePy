"""Modelo de um projeto PseudocodePy (.pvg)."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional

from app.utils.constants import FILE_EXTENSION, PROJECT_FILE

PROJECT_FORMAT_VERSION = "1.0"


@dataclass
class Project:
    """Um projeto contém algoritmos, exemplos e dados.

    Estrutura esperada::

        MeuProjeto/
        ├── projeto.pvg
        ├── principal.alg
        ├── exemplos/
        └── dados/
    """

    name: str
    root: Path
    main_file: Optional[str] = "principal.alg"
    created: str = field(default_factory=lambda: datetime.now().isoformat())

    # ------------------------------------------------------------- arquivos
    def project_file_path(self) -> Path:
        return self.root / PROJECT_FILE

    def files(self) -> list[Path]:
        """Lista os arquivos .alg do projeto (recursivamente)."""
        if not self.root.exists():
            return []
        return sorted(
            [p for p in self.root.rglob(f"*{FILE_EXTENSION}") if p.is_file()]
        )

    def open_main(self) -> Optional[Path]:
        if self.main_file:
            path = self.root / self.main_file
            if path.exists():
                return path
        files = self.files()
        return files[0] if files else None

    # --------------------------------------------------------------- JSON
    def to_dict(self) -> dict:
        return {
            "format": PROJECT_FORMAT_VERSION,
            "name": self.name,
            "main": self.main_file,
            "created": self.created,
        }

    def save(self) -> None:
        self.root.mkdir(parents=True, exist_ok=True)
        self.project_file_path().write_text(
            json.dumps(self.to_dict(), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    @classmethod
    def from_dict(cls, data: dict, root: Path) -> "Project":
        return cls(
            name=data.get("name", root.name),
            root=root,
            main_file=data.get("main"),
            created=data.get("created", datetime.now().isoformat()),
        )

    @classmethod
    def load(cls, root: Path) -> Optional["Project"]:
        """Carrega um projeto a partir da pasta que contém projeto.pvg."""
        path = root / PROJECT_FILE
        if not path.exists():
            return None
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            return cls.from_dict(data, root)
        except (json.JSONDecodeError, OSError):
            return None
