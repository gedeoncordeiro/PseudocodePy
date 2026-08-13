"""Painel lateral de projeto/arquivos e exemplos."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QStyle,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.project.project import Project
from app.utils.helpers import examples_dir


class ProjectPanel(QWidget):
    """Explorador com exemplos e arquivos do projeto aberto."""

    file_activated = Signal(str)
    open_file_requested = Signal()

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)

        title = QLabel("<b>Projeto</b>")
        open_button = QPushButton("Abrir arquivo...")
        open_button.clicked.connect(self.open_file_requested.emit)

        header = QHBoxLayout()
        header.addWidget(title)
        header.addStretch(1)
        header.addWidget(open_button)

        self._tree = QTreeWidget()
        self._tree.setHeaderHidden(True)
        self._tree.itemDoubleClicked.connect(self._on_double_click)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.addLayout(header)
        layout.addWidget(self._tree, 1)

        self._project: Optional[Project] = None
        self._populate()

    # ------------------------------------------------------------ dados
    def _populate(self) -> None:
        self._tree.clear()
        style = QApplication.style()

        examples_root = QTreeWidgetItem(["Exemplos"])
        examples_root.setIcon(0, style.standardIcon(QStyle.StandardPixmap.SP_DirIcon))
        examples_root.setExpanded(True)
        self._add_folder(examples_root, examples_dir())
        self._tree.addTopLevelItem(examples_root)

        if self._project is not None:
            project_root = QTreeWidgetItem([self._project.name])
            project_root.setIcon(0, style.standardIcon(QStyle.StandardPixmap.SP_DirIcon))
            project_root.setExpanded(True)
            self._add_folder(project_root, self._project.root)
            self._tree.addTopLevelItem(project_root)

    @staticmethod
    def _add_folder(parent: QTreeWidgetItem, folder: Path) -> None:
        if not folder.exists():
            return
        style = QApplication.style()
        for path in sorted(folder.iterdir()):
            if path.is_dir():
                child = QTreeWidgetItem([path.name])
                child.setData(0, Qt.UserRole, str(path))
                child.setIcon(0, style.standardIcon(QStyle.StandardPixmap.SP_DirIcon))
                child.setExpanded(False)
                parent.addChild(child)
                ProjectPanel._add_folder(child, path)
            elif path.suffix.lower() == ".alg":
                child = QTreeWidgetItem([path.name])
                child.setData(0, Qt.UserRole, str(path))
                child.setIcon(0, style.standardIcon(QStyle.StandardPixmap.SP_FileIcon))
                parent.addChild(child)

    def set_project(self, project: Optional[Project]) -> None:
        self._project = project
        self._populate()

    def _on_double_click(self, item: QTreeWidgetItem, _column: int) -> None:
        path = item.data(0, Qt.UserRole)
        if path:
            self.file_activated.emit(path)
