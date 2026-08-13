"""Nós da Árvore Sintática Abstrata (AST) produzidos pelo parser."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class Node:
    """Nó base: todo nó sabe em qual linha/coluna foi escrito."""

    line: int
    column: int


# ---------------------------------------------------------------------------
# Estrutura geral
# ---------------------------------------------------------------------------


@dataclass
class ProgramNode(Node):
    name: str
    declarations: list = field(default_factory=list)
    body: list = field(default_factory=list)
    trailing: list = field(default_factory=list)


@dataclass
class TypeNode(Node):
    base: str
    array_dims: Optional[list] = None  # lista de tuplas (inicio, fim)


@dataclass
class VarDeclNode(Node):
    names: list = field(default_factory=list)
    type_node: Optional[TypeNode] = None


@dataclass
class FuncDeclNode(Node):
    name: str
    params: list = field(default_factory=list)  # lista de (nome, TypeNode)
    return_type: Optional[TypeNode] = None
    local_decls: list = field(default_factory=list)
    body: list = field(default_factory=list)


@dataclass
class ProcDeclNode(Node):
    name: str
    params: list = field(default_factory=list)
    local_decls: list = field(default_factory=list)
    body: list = field(default_factory=list)


# ---------------------------------------------------------------------------
# Instruções
# ---------------------------------------------------------------------------


@dataclass
class AssignNode(Node):
    target: Optional[Node] = None
    expr: Optional[Node] = None


@dataclass
class WriteNode(Node):
    args: list = field(default_factory=list)
    newline: bool = True


@dataclass
class ReadNode(Node):
    targets: list = field(default_factory=list)


@dataclass
class IfNode(Node):
    condition: Optional[Node] = None
    then_body: list = field(default_factory=list)
    else_body: Optional[list] = None


@dataclass
class WhileNode(Node):
    condition: Optional[Node] = None
    body: list = field(default_factory=list)


@dataclass
class ForNode(Node):
    var_name: str = ""
    start: Optional[Node] = None
    end: Optional[Node] = None
    step: Optional[Node] = None
    body: list = field(default_factory=list)


@dataclass
class RepeatNode(Node):
    body: list = field(default_factory=list)
    condition: Optional[Node] = None


@dataclass
class CaseCase:
    start: Optional[Node] = None
    end: Optional[Node] = None
    body: list = field(default_factory=list)


@dataclass
class CaseNode(Node):
    expr: Optional[Node] = None
    cases: list = field(default_factory=list)
    default: Optional[list] = None


@dataclass
class CallStatementNode(Node):
    call: Optional[Node] = None


@dataclass
class ReturnNode(Node):
    value: Optional[Node] = None


# ---------------------------------------------------------------------------
# Expressões
# ---------------------------------------------------------------------------


@dataclass
class VariableNode(Node):
    name: str = ""


@dataclass
class SubscriptNode(Node):
    name: str = ""
    indices: list = field(default_factory=list)


@dataclass
class LiteralNode(Node):
    value: Any = None
    literal_type: str = "caractere"


@dataclass
class BinaryOpNode(Node):
    op: str = ""
    left: Optional[Node] = None
    right: Optional[Node] = None


@dataclass
class UnaryOpNode(Node):
    op: str = ""
    operand: Optional[Node] = None


@dataclass
class CallNode(Node):
    name: str = ""
    args: list = field(default_factory=list)
