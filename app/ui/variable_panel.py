"""Painel de variáveis exibido durante a execução/depuração."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QHeaderView,
    QTableWidget,
    QTableWidgetItem,
)


class VariablePanel(QTableWidget):
    """Tabela com Nome, Tipo e Valor de cada variável."""

    def __init__(self, parent=None) -> None:
        super().__init__(0, 3, parent)
        self.setHorizontalHeaderLabels(["Nome", "Tipo", "Valor"])
        self.verticalHeader().setVisible(False)
        self.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.setAlternatingRowColors(True)
        header = self.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.Stretch)

    def update_variables(self, items: list) -> None:
        """Recebe lista de tuplas (nome, tipo, valor)."""
        self.setRowCount(len(items))
        for row, (name, type_name, value) in enumerate(items):
            name_item = QTableWidgetItem(str(name))
            type_item = QTableWidgetItem(str(type_name))
            value_item = QTableWidgetItem(str(value))
            name_item.setFlags(name_item.flags() & ~Qt.ItemIsEditable)
            type_item.setFlags(type_item.flags() & ~Qt.ItemIsEditable)
            value_item.setFlags(value_item.flags() & ~Qt.ItemIsEditable)
            self.setItem(row, 0, name_item)
            self.setItem(row, 1, type_item)
            self.setItem(row, 2, value_item)

    def clear_panel(self) -> None:
        self.setRowCount(0)
