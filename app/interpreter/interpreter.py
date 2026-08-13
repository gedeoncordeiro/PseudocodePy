"""Interpretador do PseudocodePy: percorre a AST e executa em um runtime próprio.

O interpretador NUNCA usa ``exec``/``eval``. Ele apenas caminha pela AST e
atualiza o ambiente (escopos) e o console via a interface ``io``.

Para entrada, o ``io.read_line`` bloqueia até o usuário digitar (a interface
gráfica resolve isso com sinais/QThread mantendo a janela responsiva).

Para depuração, o hook opcional recebe ``line_hit`` (antes de cada instrução)
e ``variable_changed`` (a cada alteração de variável).
"""

from __future__ import annotations

from typing import Optional

from app.interpreter import ast_nodes as ast
from app.interpreter.environment import (
    Cell,
    Scope,
    get_array_element,
    set_array_element,
)
from app.interpreter.errors import (
    ExecutionError,
    InputError,
    SemanticError,
)

_NUMERIC_TYPES = (int, float)
_REAL_TYPE = (float,)


class FuncInfo:
    """Metadados de uma função/procedimento declarado."""

    def __init__(
        self,
        name: str,
        node: ast.Node,
        params: list,
        return_type: Optional[ast.TypeNode],
        is_function: bool,
    ) -> None:
        self.name = name
        self.node = node
        self.params = params  # lista de (nome, TypeNode)
        self.return_type = return_type
        self.is_function = is_function


class Interpreter:
    """Executor da AST. Recebe o programa, um objeto de IO e um hook opcional."""

    def __init__(self, program: ast.ProgramNode, io: object, hook: object = None) -> None:
        self.program = program
        self.io = io  # precisa de write(text) e read_line(prompt)->str
        self.hook = hook  # opcional: line_hit(node), variable_changed()
        self.global_scope = Scope()
        self.scope = self.global_scope
        self.functions: dict[str, FuncInfo] = {}
        self._return_value: Optional[object] = None
        self._return_flag = False
        self._func_depth = 0

    # ------------------------------------------------------------- hooks
    def _line_hit(self, node: ast.Node) -> None:
        if self.hook is not None and hasattr(self.hook, "line_hit"):
            self.hook.line_hit(node)

    def _notify_variable(self) -> None:
        if self.hook is not None and hasattr(self.hook, "variable_changed"):
            self.hook.variable_changed()

    # ------------------------------------------------------------- inicio
    def run(self) -> None:
        declarations = list(self.program.declarations) + list(self.program.trailing)

        # Registra funções primeiro para permitir chamadas cruzadas.
        for decl in declarations:
            if isinstance(decl, (ast.FuncDeclNode, ast.ProcDeclNode)):
                self._register_function(decl)

        # Declara as variáveis globais.
        for decl in declarations:
            if isinstance(decl, ast.VarDeclNode):
                self._declare_var(decl)

        self._execute_block(self.program.body)

    def _register_function(self, node: ast.Node) -> None:
        key = node.name.lower()
        if key in self.functions:
            raise SemanticError(
                f"A função/procedimento '{node.name}' já foi declarado.",
                node.line,
                node.column,
            )
        is_function = isinstance(node, ast.FuncDeclNode)
        self.functions[key] = FuncInfo(
            node.name,
            node,
            node.params,
            getattr(node, "return_type", None),
            is_function,
        )

    def _declare_var(self, node: ast.VarDeclNode) -> None:
        for name in node.names:
            cell = Cell(name, node.type_node.base, array_dims=node.type_node.array_dims)
            self.scope.declare(cell)
            self._notify_variable()

    def _declare_local(self, node: ast.VarDeclNode) -> None:
        for name in node.names:
            cell = Cell(name, node.type_node.base, array_dims=node.type_node.array_dims)
            self.scope.declare(cell)
            self._notify_variable()

    # ------------------------------------------------------------ blocos
    def _execute_block(self, statements: list) -> None:
        for statement in statements:
            self._line_hit(statement)
            self._execute(statement)
            if self._return_flag:
                break

    def _execute(self, node: ast.Node) -> None:
        if isinstance(node, ast.AssignNode):
            self._exec_assign(node)
        elif isinstance(node, ast.WriteNode):
            self._exec_write(node)
        elif isinstance(node, ast.ReadNode):
            self._exec_read(node)
        elif isinstance(node, ast.IfNode):
            self._exec_if(node)
        elif isinstance(node, ast.WhileNode):
            self._exec_while(node)
        elif isinstance(node, ast.ForNode):
            self._exec_for(node)
        elif isinstance(node, ast.RepeatNode):
            self._exec_repeat(node)
        elif isinstance(node, ast.CaseNode):
            self._exec_case(node)
        elif isinstance(node, ast.CallStatementNode):
            self._exec_call_statement(node)
        elif isinstance(node, ast.ReturnNode):
            self._exec_return(node)
        else:
            raise ExecutionError(
                "Instrução desconhecida.",
                getattr(node, "line", None),
                getattr(node, "column", None),
            )

    # -------------------------------------------------------- instruções
    def _exec_assign(self, node: ast.AssignNode) -> None:
        value = self._eval(node.expr)
        target = node.target

        if isinstance(target, ast.VariableNode):
            cell = self._get_cell(target.name, node.line, node.column)
            self._check_value_type(cell, value, node.line, cell.name)
            cell.value = value
        elif isinstance(target, ast.SubscriptNode):
            cell = self._get_cell(target.name, node.line, node.column)
            if not cell.is_array:
                raise SemanticError(
                    f"A variável '{target.name}' não é um vetor.",
                    node.line,
                    node.column,
                )
            indices = self._eval_indices(target, cell, node.line)
            self._check_value_type(cell, value, node.line, f"{target.name}[...]")
            set_array_element(cell.value, indices, cell.array_dims, value, node.line)
        else:
            raise ExecutionError("Destino de atribuição inválido.", node.line, node.column)
        self._notify_variable()

    def _exec_write(self, node: ast.WriteNode) -> None:
        parts: list[str] = []
        for arg in node.args:
            value = self._eval(arg)
            parts.append(self._to_string(value, node.line))
        text = "".join(parts)
        if node.newline:
            text += "\n"
        self.io.write(text)

    def _exec_read(self, node: ast.ReadNode) -> None:
        for target in node.targets:
            raw = self.io.read_line("")
            if isinstance(target, ast.VariableNode):
                cell = self._get_cell(target.name, node.line, node.column)
                cell.value = self._convert_input(raw, cell, node.line)
            elif isinstance(target, ast.SubscriptNode):
                cell = self._get_cell(target.name, node.line, node.column)
                if not cell.is_array:
                    raise SemanticError(
                        f"A variável '{target.name}' não é um vetor.",
                        node.line,
                        node.column,
                    )
                indices = self._eval_indices(target, cell, node.line)
                value = self._convert_input(raw, cell, node.line)
                set_array_element(cell.value, indices, cell.array_dims, value, node.line)
            else:
                raise ExecutionError("Destino inválido em leia.", node.line, node.column)
            self._notify_variable()

    def _exec_if(self, node: ast.IfNode) -> None:
        condition = self._eval(node.condition)
        if not isinstance(condition, bool):
            raise ExecutionError(
                "A condição do 'se' deve ser lógica (verdadeiro ou falso).",
                node.line,
                node.column,
            )
        if condition:
            self._execute_block(node.then_body)
        elif node.else_body is not None:
            self._execute_block(node.else_body)

    def _exec_while(self, node: ast.WhileNode) -> None:
        while True:
            if self._return_flag:
                break
            condition = self._eval(node.condition)
            if not isinstance(condition, bool):
                raise ExecutionError(
                    "A condição do 'enquanto' deve ser lógica (verdadeiro ou falso).",
                    node.line,
                    node.column,
                )
            if not condition:
                break
            self._execute_block(node.body)

    def _exec_for(self, node: ast.ForNode) -> None:
        start = self._eval(node.start)
        end = self._eval(node.end)
        step = self._eval(node.step) if node.step is not None else 1

        for value, label in ((start, "início"), (end, "fim"), (step, "passo")):
            if isinstance(value, bool) or not isinstance(value, int):
                raise ExecutionError(
                    f"O {label} do 'para' deve ser um número inteiro.",
                    node.line,
                    node.column,
                )
        if step == 0:
            raise ExecutionError("O 'passo' do 'para' não pode ser zero.", node.line, node.column)

        cell = self.scope.get_cell(node.var_name)
        if cell is None:
            cell = Cell(node.var_name, "inteiro")
            self.scope.declare(cell)
            self._notify_variable()
        elif cell.is_array or cell.type_name not in ("inteiro", "real"):
            raise ExecutionError(
                f"A variável '{node.var_name}' não pode ser usada como contador do 'para'.",
                node.line,
                node.column,
            )

        current = start
        if step > 0:
            while current <= end:
                if self._return_flag:
                    break
                cell.value = current
                self._notify_variable()
                self._execute_block(node.body)
                current += step
        else:
            while current >= end:
                if self._return_flag:
                    break
                cell.value = current
                self._notify_variable()
                self._execute_block(node.body)
                current += step

    def _exec_repeat(self, node: ast.RepeatNode) -> None:
        while True:
            if self._return_flag:
                break
            self._execute_block(node.body)
            if self._return_flag:
                break
            condition = self._eval(node.condition)
            if not isinstance(condition, bool):
                raise ExecutionError(
                    "A condição do 'repita...ate' deve ser lógica (verdadeiro ou falso).",
                    node.line,
                    node.column,
                )
            if condition:
                break

    def _exec_case(self, node: ast.CaseNode) -> None:
        value = self._eval(node.expr)
        for case in node.cases:
            start_value = self._eval(case.start)
            if case.end is not None:
                end_value = self._eval(case.end)
                if (
                    isinstance(value, _NUMERIC_TYPES)
                    and not isinstance(value, bool)
                    and isinstance(start_value, _NUMERIC_TYPES)
                    and not isinstance(start_value, bool)
                    and isinstance(end_value, _NUMERIC_TYPES)
                    and not isinstance(end_value, bool)
                ):
                    if start_value <= value <= end_value:
                        self._execute_block(case.body)
                        return
                else:
                    if self._values_equal(value, start_value) or self._values_equal(value, end_value):
                        self._execute_block(case.body)
                        return
            else:
                if self._values_equal(value, start_value):
                    self._execute_block(case.body)
                    return
        if node.default is not None:
            self._execute_block(node.default)

    def _exec_call_statement(self, node: ast.CallStatementNode) -> None:
        self._call_function(node.call.name, node.call.args, node.line, node.column)

    def _exec_return(self, node: ast.ReturnNode) -> None:
        if self._func_depth == 0:
            raise SemanticError(
                "'retorne' só pode ser usado dentro de uma função.",
                node.line,
                node.column,
            )
        value = self._eval(node.value) if node.value is not None else None
        self._return_value = value
        self._return_flag = True

    # ----------------------------------------------------------- funções
    def _call_function(self, name: str, arg_nodes: list, line: int, column: int) -> object:
        info = self.functions.get(name.lower())
        if info is None:
            raise SemanticError(
                f"A função ou procedimento '{name}' não foi declarado.",
                line,
                column,
                hint="Declare a função/procedimento antes de usá-lo.",
            )
        if len(arg_nodes) != len(info.params):
            raise ExecutionError(
                f"A função '{info.name}' espera {len(info.params)} argumento(s), "
                f"mas recebeu {len(arg_nodes)}.",
                line,
                column,
            )

        arg_values = [self._eval(arg) for arg in arg_nodes]

        old_scope = self.scope
        saved_flag = self._return_flag
        saved_value = self._return_value

        new_scope = Scope(old_scope)
        self.scope = new_scope
        self._func_depth += 1
        self._return_flag = False
        self._return_value = None

        returned = False
        result = None
        try:
            for (param_name, param_type), param_value in zip(info.params, arg_values):
                cell = Cell(param_name, param_type.base, array_dims=param_type.array_dims)
                self._check_value_type(cell, param_value, line, param_name)
                cell.value = param_value
                new_scope.declare(cell)
                self._notify_variable()

            for decl in info.node.local_decls:
                if isinstance(decl, ast.VarDeclNode):
                    self._declare_local(decl)

            self._execute_block(info.node.body)
            returned = self._return_flag
            result = self._return_value

            if info.is_function:
                if not returned:
                    raise ExecutionError(
                        f"A função '{info.name}' terminou sem 'retorne'.",
                        line,
                        column,
                    )
                if info.return_type is None:
                    raise ExecutionError(
                        f"A função '{info.name}' não declarou o tipo de retorno.",
                        line,
                        column,
                        hint='Use ": inteiro", ": real", ": caractere" ou ": logico" após o nome.',
                    )
                self._check_base_type(info.return_type.base, result, line, info.name)
        finally:
            self.scope = old_scope
            self._func_depth -= 1
            self._return_flag = saved_flag
            self._return_value = saved_value

        return result

    # ------------------------------------------------------- expressões
    def _eval(self, node: ast.Node) -> object:
        if isinstance(node, ast.LiteralNode):
            return node.value
        if isinstance(node, ast.VariableNode):
            cell = self._get_cell(node.name, node.line, node.column)
            return cell.value
        if isinstance(node, ast.SubscriptNode):
            cell = self._get_cell(node.name, node.line, node.column)
            if not cell.is_array:
                raise SemanticError(
                    f"A variável '{node.name}' não é um vetor.",
                    node.line,
                    node.column,
                )
            indices = self._eval_indices(node, cell, node.line)
            return get_array_element(cell.value, indices, cell.array_dims, node.line)
        if isinstance(node, ast.BinaryOpNode):
            return self._eval_binary(node)
        if isinstance(node, ast.UnaryOpNode):
            return self._eval_unary(node)
        if isinstance(node, ast.CallNode):
            return self._call_function(node.name, node.args, node.line, node.column)
        raise ExecutionError(
            "Expressão inválida.",
            getattr(node, "line", None),
            getattr(node, "column", None),
        )

    def _eval_indices(self, node: ast.SubscriptNode, cell: Cell, line: int) -> list:
        indices = [self._eval(index) for index in node.indices]
        if len(indices) != len(cell.array_dims):
            raise ExecutionError(
                f"O vetor '{cell.name}' espera {len(cell.array_dims)} índice(s), "
                f"mas recebeu {len(indices)}.",
                line,
                node.column,
            )
        for index in indices:
            if isinstance(index, bool) or not isinstance(index, int):
                raise ExecutionError(
                    "Índice do vetor deve ser um número inteiro.",
                    line,
                    node.column,
                )
        return indices

    def _eval_binary(self, node: ast.BinaryOpNode) -> object:
        op = node.op

        # Operadores lógicos com curto-circuito.
        if op == "e":
            left = self._eval(node.left)
            if not isinstance(left, bool):
                raise ExecutionError("O operador 'e' exige valores lógicos.", node.line, node.column)
            if not left:
                return False
            right = self._eval(node.right)
            if not isinstance(right, bool):
                raise ExecutionError("O operador 'e' exige valores lógicos.", node.line, node.column)
            return left and right

        if op == "ou":
            left = self._eval(node.left)
            if not isinstance(left, bool):
                raise ExecutionError("O operador 'ou' exige valores lógicos.", node.line, node.column)
            if left:
                return True
            right = self._eval(node.right)
            if not isinstance(right, bool):
                raise ExecutionError("O operador 'ou' exige valores lógicos.", node.line, node.column)
            return left or right

        left = self._eval(node.left)
        right = self._eval(node.right)

        if op == "+":
            return self._add(left, right, node.line)
        if op == "-":
            return self._arith(left, right, node.line, lambda a, b: a - b, "subtração")
        if op == "*":
            return self._arith(left, right, node.line, lambda a, b: a * b, "multiplicação")
        if op == "/":
            return self._divide(left, right, node.line)
        if op == "%":
            return self._mod(left, right, node.line)
        if op == "=":
            return self._values_equal(left, right)
        if op == "<>":
            return not self._values_equal(left, right)
        if op == "<":
            return self._compare(left, right, node.line) < 0
        if op == ">":
            return self._compare(left, right, node.line) > 0
        if op == "<=":
            return self._compare(left, right, node.line) <= 0
        if op == ">=":
            return self._compare(left, right, node.line) >= 0

        raise ExecutionError(f"Operador desconhecido: {op}", node.line, node.column)

    def _eval_unary(self, node: ast.UnaryOpNode) -> object:
        if node.op == "nao":
            value = self._eval(node.operand)
            if not isinstance(value, bool):
                raise ExecutionError(
                    "O operador 'nao' exige um valor lógico.",
                    node.line,
                    node.column,
                )
            return not value
        if node.op == "-":
            value = self._eval(node.operand)
            if isinstance(value, bool) or not isinstance(value, _NUMERIC_TYPES):
                raise ExecutionError(
                    "O sinal negativo exige um valor numérico.",
                    node.line,
                    node.column,
                )
            return -value
        raise ExecutionError(f"Operador unário desconhecido: {node.op}", node.line, node.column)

    # ------------------------------------------------------ operações
    @staticmethod
    def _values_equal(left: object, right: object) -> bool:
        if isinstance(left, bool) or isinstance(right, bool):
            return isinstance(left, bool) and isinstance(right, bool) and left == right
        return left == right

    def _add(self, left: object, right: object, line: int) -> object:
        if isinstance(left, str) or isinstance(right, str):
            return self._to_string(left, line) + self._to_string(right, line)
        return self._arith(left, right, line, lambda a, b: a + b, "adição")

    def _arith(
        self,
        left: object,
        right: object,
        line: int,
        operation,
        op_name: str,
    ) -> object:
        if isinstance(left, bool) or isinstance(right, bool):
            raise ExecutionError(
                f"A {op_name} não pode ser aplicada a valores lógicos.",
                line,
            )
        if isinstance(left, str) or isinstance(right, str):
            raise ExecutionError(
                f"A {op_name} não pode ser aplicada a caracteres.",
                line,
            )
        if not isinstance(left, _NUMERIC_TYPES) or not isinstance(right, _NUMERIC_TYPES):
            raise ExecutionError(f"Valores inválidos para a {op_name}.", line)
        return operation(left, right)

    def _divide(self, left: object, right: object, line: int) -> object:
        if isinstance(left, bool) or isinstance(right, bool):
            raise ExecutionError("A divisão não pode ser aplicada a valores lógicos.", line)
        if isinstance(left, str) or isinstance(right, str):
            raise ExecutionError("A divisão não pode ser aplicada a caracteres.", line)
        if not isinstance(left, _NUMERIC_TYPES) or not isinstance(right, _NUMERIC_TYPES):
            raise ExecutionError("Valores inválidos para a divisão.", line)
        if right == 0:
            raise ExecutionError("Divisão por zero.", line)
        return left / right  # divisão sempre resulta em real

    def _mod(self, left: object, right: object, line: int) -> object:
        if (
            isinstance(left, bool)
            or isinstance(right, bool)
            or isinstance(left, str)
            or isinstance(right, str)
            or not isinstance(left, _NUMERIC_TYPES)
            or not isinstance(right, _NUMERIC_TYPES)
        ):
            raise ExecutionError("O operador '%' exige valores numéricos.", line)
        if right == 0:
            raise ExecutionError("Divisão por zero (resto).", line)
        return left % right

    def _compare(self, left: object, right: object, line: int) -> int:
        if isinstance(left, bool) and isinstance(right, bool):
            return (left > right) - (left < right)
        if (
            isinstance(left, _NUMERIC_TYPES)
            and not isinstance(left, bool)
            and isinstance(right, _NUMERIC_TYPES)
            and not isinstance(right, bool)
        ):
            return (left > right) - (left < right)
        if isinstance(left, str) and isinstance(right, str):
            return (left > right) - (left < right)
        raise ExecutionError(
            "Comparação inválida entre valores de tipos diferentes.",
            line,
        )

    # -------------------------------------------------------- utilitários
    def _get_cell(self, name: str, line: int, column: int) -> Cell:
        cell = self.scope.get_cell(name)
        if cell is None:
            raise SemanticError(
                f"A variável '{name}' não foi declarada.",
                line,
                column,
                hint="Declare a variável na seção 'var' do algoritmo.",
            )
        return cell

    def _check_value_type(self, cell: Cell, value: object, line: int, label: str) -> None:
        self._check_base_type(cell.type_name, value, line, label)

    def _check_base_type(self, base: str, value: object, line: int, label: str) -> None:
        ok = False
        if base == "inteiro":
            ok = isinstance(value, int) and not isinstance(value, bool)
        elif base == "real":
            ok = isinstance(value, _NUMERIC_TYPES) and not isinstance(value, bool)
        elif base == "caractere":
            ok = isinstance(value, str)
        elif base == "logico":
            ok = isinstance(value, bool)
        if not ok:
            raise SemanticError(
                f"Tipo incompatível: '{label}' é do tipo {base}, mas recebeu um valor "
                f"do tipo {self._type_name(value)}.",
                line,
                hint="Verifique o tipo declarado da variável e o valor atribuído.",
            )

    @staticmethod
    def _type_name(value: object) -> str:
        if isinstance(value, bool):
            return "logico"
        if isinstance(value, int):
            return "inteiro"
        if isinstance(value, float):
            return "real"
        if isinstance(value, str):
            return "caractere"
        if isinstance(value, list):
            return "vetor"
        return type(value).__name__

    def _to_string(self, value: object, line: int) -> str:
        if isinstance(value, bool):
            return "verdadeiro" if value else "falso"
        if isinstance(value, float):
            if value.is_integer():
                return str(int(value))
            return f"{value:.10g}"
        if isinstance(value, list):
            raise ExecutionError(
                "Não é possível exibir um vetor inteiro; exiba os elementos individualmente.",
                line,
            )
        return str(value)

    def _convert_input(self, raw: str, cell: Cell, line: int) -> object:
        base = cell.type_name
        text = raw.strip()
        try:
            if base == "inteiro":
                try:
                    return int(text)
                except ValueError:
                    converted = float(text)
                    if converted.is_integer():
                        return int(converted)
                    raise ValueError
            if base == "real":
                return float(text)
            if base == "caractere":
                return raw.rstrip("\r\n")
            if base == "logico":
                lowered = text.lower()
                if lowered in ("verdadeiro", "true", "v", "1"):
                    return True
                if lowered in ("falso", "false", "f", "0"):
                    return False
                raise ValueError
        except (ValueError, TypeError):
            raise InputError(
                f"Não foi possível converter \"{text}\" para o tipo {base}.",
                line,
                hint=f"Digite um valor do tipo {base} (ex.: 18 para inteiro).",
            )
        return raw
