"""Parser do PseudocodePy: transforma tokens em AST (recursive descent).

A gramática é derivada da linguagem tradicional do VisualG, com tolerância a
maiúsculas/minúsculas (o lexer já normaliza palavras reservadas para minúsculas).

Estrutura principal::

    algoritmo <nome opcional>
       declarações (var, funcao, procedimento)
    inicio
       instruções
    fimalgoritmo
    [funções/procedimentos declarados após o fimalgoritmo]
"""

from __future__ import annotations

from app.interpreter import ast_nodes as ast
from app.interpreter.errors import ParseError
from app.interpreter.tokens import TYPE_WORDS, Token, TokenType

_EXPRESSION_START = (
    TokenType.INTEGER,
    TokenType.REAL,
    TokenType.STRING,
    TokenType.BOOLEAN,
    TokenType.IDENTIFIER,
    TokenType.LPAREN,
    TokenType.MINUS,
)


class Parser:
    """Analisador sintático recursivo descendente."""

    def __init__(self, tokens: list[Token]) -> None:
        self.tokens = tokens
        self.pos = 0

    # ---------------------------------------------------------------- util
    def current(self) -> Token:
        return self.tokens[self.pos]

    def peek(self, offset: int = 1) -> Token:
        index = min(self.pos + offset, len(self.tokens) - 1)
        return self.tokens[index]

    def advance(self) -> Token:
        token = self.tokens[self.pos]
        if token.type != TokenType.EOF:
            self.pos += 1
        return token

    def check(self, token_type: TokenType) -> bool:
        return self.current().type == token_type

    def check_keyword(self, word: str) -> bool:
        token = self.current()
        return token.type == TokenType.KEYWORD and token.value == word

    def expect(self, token_type: TokenType, message: str | None = None) -> Token:
        if self.check(token_type):
            return self.advance()
        token = self.current()
        raise ParseError(
            message or f"Esperado {self._describe_type(token_type)}, encontrado '{self._describe(token)}'.",
            token.line,
            token.column,
        )

    def expect_keyword(self, word: str) -> Token:
        if self.check_keyword(word):
            return self.advance()
        token = self.current()
        raise ParseError(
            f"Esperado '{word}', encontrado '{self._describe(token)}'.",
            token.line,
            token.column,
        )

    def skip_newlines(self) -> None:
        while self.check(TokenType.NEWLINE):
            self.advance()

    @staticmethod
    def _describe_type(token_type: TokenType) -> str:
        names = {
            TokenType.IDENTIFIER: "um nome",
            TokenType.COLON: "':'",
            TokenType.LPAREN: "'('",
            TokenType.RPAREN: "')'",
            TokenType.LBRACKET: "'['",
            TokenType.RBRACKET: "']'",
            TokenType.COMMA: "','",
            TokenType.ASSIGN: "'<-'",
            TokenType.DOTDOT: "'..'",
        }
        return names.get(token_type, token_type.name.lower())

    def _describe(self, token: Token) -> str:
        if token.type == TokenType.EOF:
            return "fim do arquivo"
        if token.type == TokenType.NEWLINE:
            return "fim de linha"
        if token.type in (TokenType.KEYWORD, TokenType.IDENTIFIER):
            return str(token.value)
        if token.type in (TokenType.STRING, TokenType.INTEGER, TokenType.REAL):
            return repr(token.value)
        return str(token.value) if token.value is not None else token.type.name.lower()

    def _at_expression_start(self) -> bool:
        token = self.current()
        if token.type in _EXPRESSION_START:
            return True
        return token.type == TokenType.KEYWORD and token.value == "nao"

    # ------------------------------------------------------------ programa
    def parse(self) -> ast.ProgramNode:
        self.skip_newlines()
        if not self.check_keyword("algoritmo"):
            token = self.current()
            raise ParseError(
                "O algoritmo deve começar com a palavra 'algoritmo'.",
                token.line,
                token.column,
                hint='Exemplo: algoritmo "Meu Programa"',
            )
        start = self.advance()

        name = "Sem título"
        if self.check(TokenType.STRING):
            name = self.advance().value

        declarations = self.parse_declarations()
        self.expect_keyword("inicio")
        body = self.parse_block({"fimalgoritmo"}, "algoritmo")
        self.expect_keyword("fimalgoritmo")
        trailing = self.parse_trailing()
        self.skip_newlines()

        if not self.check(TokenType.EOF):
            token = self.current()
            raise ParseError(
                f"Conteúdo inesperado após 'fimalgoritmo': '{self._describe(token)}'.",
                token.line,
                token.column,
            )
        return ast.ProgramNode(
            line=start.line,
            column=start.column,
            name=name,
            declarations=declarations,
            body=body,
            trailing=trailing,
        )

    def parse_declarations(self) -> list:
        declarations: list = []
        while True:
            self.skip_newlines()
            if self.check(TokenType.EOF):
                token = self.current()
                raise ParseError(
                    "Esperado 'inicio'. O algoritmo está incompleto.",
                    token.line,
                    token.column,
                )
            if self.check_keyword("inicio"):
                break
            if self.check_keyword("var"):
                self.advance()
                continue
            if self.check_keyword("funcao"):
                declarations.append(self.parse_func())
                continue
            if self.check_keyword("procedimento"):
                declarations.append(self.parse_proc())
                continue
            if self.check(TokenType.IDENTIFIER):
                declarations.append(self.parse_var_decl())
                continue
            token = self.current()
            raise ParseError(
                f"Declaração inválida: '{self._describe(token)}'.",
                token.line,
                token.column,
            )
        return declarations

    def parse_trailing(self) -> list:
        declarations: list = []
        while True:
            self.skip_newlines()
            if self.check(TokenType.EOF):
                break
            if self.check_keyword("funcao"):
                declarations.append(self.parse_func())
            elif self.check_keyword("procedimento"):
                declarations.append(self.parse_proc())
            else:
                token = self.current()
                raise ParseError(
                    f"Esperado 'funcao' ou 'procedimento' após o fimalgoritmo, "
                    f"encontrado '{self._describe(token)}'.",
                    token.line,
                    token.column,
                )
        return declarations

    # ---------------------------------------------------------- declarações
    def parse_var_decl(self) -> ast.VarDeclNode:
        first = self.expect(TokenType.IDENTIFIER, "Esperado nome de variável.")
        names = [first.value]
        while self.check(TokenType.COMMA):
            self.advance()
            token = self.expect(TokenType.IDENTIFIER, "Esperado nome de variável após ','.")
            names.append(token.value)
        self.expect(TokenType.COLON, "Esperado ':' após o nome da variável.")
        type_node = self.parse_type_decl()
        return ast.VarDeclNode(
            line=first.line,
            column=first.column,
            names=names,
            type_node=type_node,
        )

    def parse_type_decl(self) -> ast.TypeNode:
        token = self.current()
        if self.check_keyword("vetor"):
            self.advance()
            self.expect(TokenType.LBRACKET, "Esperado '[' após 'vetor'.")
            dims = [self.parse_dim()]
            while self.check(TokenType.COMMA):
                self.advance()
                dims.append(self.parse_dim())
            self.expect(TokenType.RBRACKET, "Esperado ']' após os limites do vetor.")
            self.expect_keyword("de")
            base = self.expect(TokenType.KEYWORD, "Esperado o tipo dos elementos do vetor.")
            if base.value not in TYPE_WORDS:
                raise ParseError(
                    f"Tipo inválido de vetor: '{base.value}'.",
                    base.line,
                    base.column,
                    hint="Use inteiro, real, caractere ou logico.",
                )
            return ast.TypeNode(line=token.line, column=token.column, base=base.value, array_dims=dims)

        if token.type == TokenType.KEYWORD and token.value in TYPE_WORDS:
            self.advance()
            return ast.TypeNode(line=token.line, column=token.column, base=token.value, array_dims=None)

        raise ParseError(
            f"Esperado um tipo (inteiro, real, caractere ou logico), encontrado '{self._describe(token)}'.",
            token.line,
            token.column,
        )

    def parse_dim(self) -> tuple:
        start = self.expect(TokenType.INTEGER, "Esperado número inteiro nos limites do vetor.")
        self.expect(TokenType.DOTDOT, "Esperado '..' entre os limites do vetor.")
        end = self.expect(TokenType.INTEGER, "Esperado número inteiro nos limites do vetor.")
        if start.value > end.value:
            raise ParseError(
                "O limite inferior do vetor não pode ser maior que o superior.",
                start.line,
                start.column,
            )
        return (start.value, end.value)

    def parse_params(self) -> list:
        self.expect(TokenType.LPAREN, "Esperado '(' após o nome.")
        params: list = []
        if self.check(TokenType.RPAREN):
            self.advance()
            return params
        while True:
            first = self.expect(TokenType.IDENTIFIER, "Esperado nome de parâmetro.")
            names = [first.value]
            while self.check(TokenType.COMMA):
                self.advance()
                names.append(self.expect(TokenType.IDENTIFIER, "Esperado nome de parâmetro.").value)
            self.expect(TokenType.COLON, "Esperado ':' após os parâmetros.")
            type_node = self.parse_type_decl()
            for name in names:
                params.append((name, type_node))
            if self.check(TokenType.SEMICOLON):
                self.advance()
                continue
            break
        self.expect(TokenType.RPAREN, "Esperado ')' após os parâmetros.")
        return params

    def parse_local_decls(self) -> list:
        """Declarações locais (seção 'var') dentro de funções/procedimentos."""
        declarations: list = []
        while True:
            self.skip_newlines()
            if self.check_keyword("var"):
                self.advance()
                continue
            if self.check_keyword("inicio"):
                break
            if self.check(TokenType.IDENTIFIER):
                declarations.append(self.parse_var_decl())
                continue
            break
        return declarations

    def parse_func(self) -> ast.FuncDeclNode:
        start = self.expect_keyword("funcao")
        name = self.expect(TokenType.IDENTIFIER, "Esperado nome da função.")
        params = self.parse_params()
        return_type = None
        if self.check(TokenType.COLON):
            self.advance()
            return_type = self.parse_type_decl()
        local_decls = self.parse_local_decls()
        self.expect_keyword("inicio")
        body = self.parse_block({"fimfuncao"}, "função")
        self.expect_keyword("fimfuncao")
        return ast.FuncDeclNode(
            line=start.line,
            column=start.column,
            name=name.value,
            params=params,
            return_type=return_type,
            local_decls=local_decls,
            body=body,
        )

    def parse_proc(self) -> ast.ProcDeclNode:
        start = self.expect_keyword("procedimento")
        name = self.expect(TokenType.IDENTIFIER, "Esperado nome do procedimento.")
        params = self.parse_params()
        local_decls = self.parse_local_decls()
        self.expect_keyword("inicio")
        body = self.parse_block({"fimprocedimento"}, "procedimento")
        self.expect_keyword("fimprocedimento")
        return ast.ProcDeclNode(
            line=start.line,
            column=start.column,
            name=name.value,
            params=params,
            local_decls=local_decls,
            body=body,
        )

    # ------------------------------------------------------------- blocos
    def parse_block(self, terminators: set, label: str) -> list:
        statements: list = []
        while True:
            self.skip_newlines()
            token = self.current()
            if token.type == TokenType.EOF:
                expected = sorted(terminators)[0]
                raise ParseError(
                    f"O bloco do {label} não foi encerrado corretamente. Esperado '{expected}'.",
                    token.line,
                    token.column,
                )
            if token.type == TokenType.KEYWORD and token.value in terminators:
                break
            statements.append(self.parse_statement())
        return statements

    # --------------------------------------------------------- instruções
    def parse_statement(self) -> ast.Node:
        token = self.current()
        if token.type == TokenType.KEYWORD:
            word = token.value
            if word == "escreva":
                return self.parse_write(False)
            if word == "escreval":
                return self.parse_write(True)
            if word == "leia":
                return self.parse_read()
            if word == "se":
                return self.parse_if()
            if word == "enquanto":
                return self.parse_while()
            if word == "para":
                return self.parse_for()
            if word == "repita":
                return self.parse_repeat()
            if word == "escolha":
                return self.parse_case()
            if word == "retorne":
                return self.parse_return()
            raise ParseError(
                f"A palavra '{word}' não pode iniciar uma instrução aqui.",
                token.line,
                token.column,
            )
        if token.type == TokenType.IDENTIFIER:
            return self.parse_assign_or_call()
        raise ParseError(
            f"Instrução inválida: '{self._describe(token)}'.",
            token.line,
            token.column,
        )

    def parse_write(self, newline: bool) -> ast.WriteNode:
        start = self.advance()
        self.expect(TokenType.LPAREN, "Esperado '(' após escreva/escreval.")
        args: list = []
        if not self.check(TokenType.RPAREN):
            args.append(self.parse_expression())
            while self.check(TokenType.COMMA):
                self.advance()
                args.append(self.parse_expression())
        self.expect(TokenType.RPAREN, "Esperado ')' para fechar escreva/escreval.")
        return ast.WriteNode(line=start.line, column=start.column, args=args, newline=newline)

    def parse_read(self) -> ast.ReadNode:
        start = self.advance()
        self.expect(TokenType.LPAREN, "Esperado '(' após leia.")
        targets = [self.parse_read_target()]
        while self.check(TokenType.COMMA):
            self.advance()
            targets.append(self.parse_read_target())
        self.expect(TokenType.RPAREN, "Esperado ')' para fechar leia.")
        return ast.ReadNode(line=start.line, column=start.column, targets=targets)

    def parse_read_target(self) -> ast.Node:
        name = self.expect(TokenType.IDENTIFIER, "Esperado nome de variável em leia.")
        if self.check(TokenType.LBRACKET):
            indices = self.parse_indices()
            return ast.SubscriptNode(
                line=name.line, column=name.column, name=name.value, indices=indices
            )
        return ast.VariableNode(line=name.line, column=name.column, name=name.value)

    def parse_indices(self) -> list:
        self.expect(TokenType.LBRACKET, "Esperado '[' para o índice.")
        indices = [self.parse_expression()]
        while self.check(TokenType.COMMA):
            self.advance()
            indices.append(self.parse_expression())
        self.expect(TokenType.RBRACKET, "Esperado ']' após o índice.")
        return indices

    def parse_if(self) -> ast.IfNode:
        start = self.advance()
        condition = self.parse_expression()
        self.expect_keyword("entao")
        then_body = self.parse_block({"senao", "fimse"}, "se")
        else_body = None
        if self.check_keyword("senao"):
            self.advance()
            else_body = self.parse_block({"fimse"}, "se")
        self.expect_keyword("fimse")
        return ast.IfNode(
            line=start.line,
            column=start.column,
            condition=condition,
            then_body=then_body,
            else_body=else_body,
        )

    def parse_while(self) -> ast.WhileNode:
        start = self.advance()
        condition = self.parse_expression()
        self.expect_keyword("faca")
        body = self.parse_block({"fimenquanto"}, "enquanto")
        self.expect_keyword("fimenquanto")
        return ast.WhileNode(line=start.line, column=start.column, condition=condition, body=body)

    def parse_for(self) -> ast.ForNode:
        start = self.advance()
        var = self.expect(TokenType.IDENTIFIER, "Esperado nome da variável de controle do 'para'.")
        self.expect_keyword("de")
        start_expr = self.parse_expression()
        self.expect_keyword("ate")
        end_expr = self.parse_expression()
        step = None
        if self.check_keyword("passo"):
            self.advance()
            step = self.parse_expression()
        self.expect_keyword("faca")
        body = self.parse_block({"fimpara"}, "para")
        self.expect_keyword("fimpara")
        return ast.ForNode(
            line=start.line,
            column=start.column,
            var_name=var.value,
            start=start_expr,
            end=end_expr,
            step=step,
            body=body,
        )

    def parse_repeat(self) -> ast.RepeatNode:
        start = self.advance()
        body = self.parse_block({"ate"}, "repita")
        self.expect_keyword("ate")
        condition = self.parse_expression()
        return ast.RepeatNode(line=start.line, column=start.column, body=body, condition=condition)

    def parse_case(self) -> ast.CaseNode:
        start = self.advance()
        expr = self.parse_expression()
        cases: list = []
        default = None
        while True:
            self.skip_newlines()
            if self.check_keyword("caso"):
                self.advance()
                case_start = self.parse_expression()
                case_end = None
                if self.check(TokenType.DOTDOT):
                    self.advance()
                    case_end = self.parse_expression()
                body = self.parse_block({"caso", "outrocaso", "fimescolha"}, "escolha")
                cases.append(ast.CaseCase(start=case_start, end=case_end, body=body))
                continue
            if self.check_keyword("outrocaso"):
                self.advance()
                default = self.parse_block({"fimescolha"}, "escolha")
                continue
            if self.check_keyword("fimescolha"):
                self.advance()
                break
            token = self.current()
            raise ParseError(
                f"Esperado 'caso', 'outrocaso' ou 'fimescolha', encontrado '{self._describe(token)}'.",
                token.line,
                token.column,
            )
        return ast.CaseNode(line=start.line, column=start.column, expr=expr, cases=cases, default=default)

    def parse_return(self) -> ast.ReturnNode:
        start = self.advance()
        value = None
        if self._at_expression_start():
            value = self.parse_expression()
        return ast.ReturnNode(line=start.line, column=start.column, value=value)

    def parse_assign_or_call(self) -> ast.Node:
        name_token = self.expect(TokenType.IDENTIFIER)
        name = name_token.value

        if self.check(TokenType.ASSIGN):
            self.advance()  # <-
            expr = self.parse_expression()
            target = ast.VariableNode(line=name_token.line, column=name_token.column, name=name)
            return ast.AssignNode(line=name_token.line, column=name_token.column, target=target, expr=expr)

        if self.check(TokenType.LBRACKET):
            indices = self.parse_indices()
            target = ast.SubscriptNode(line=name_token.line, column=name_token.column, name=name, indices=indices)
            self.expect(TokenType.ASSIGN, "Esperado '<-' após o índice do vetor.")
            expr = self.parse_expression()
            return ast.AssignNode(line=name_token.line, column=name_token.column, target=target, expr=expr)

        if self.check(TokenType.LPAREN):
            call = self.parse_call_after_name(name_token)
            return ast.CallStatementNode(line=name_token.line, column=name_token.column, call=call)

        raise ParseError(
            f"Esperado '<-' (atribuição) ou '(' (chamada) após '{name}'.",
            name_token.line,
            name_token.column,
            hint="Para atribuir um valor, use '<-' (ex.: x <- 10).",
        )

    # ------------------------------------------------------- expressões
    def parse_expression(self) -> ast.Node:
        return self.parse_or()

    def parse_or(self) -> ast.Node:
        left = self.parse_and()
        while self.check_keyword("ou"):
            op = self.advance().value
            right = self.parse_and()
            left = ast.BinaryOpNode(line=left.line, column=left.column, op=op, left=left, right=right)
        return left

    def parse_and(self) -> ast.Node:
        left = self.parse_relational()
        while self.check_keyword("e"):
            op = self.advance().value
            right = self.parse_relational()
            left = ast.BinaryOpNode(line=left.line, column=left.column, op=op, left=left, right=right)
        return left

    def parse_relational(self) -> ast.Node:
        left = self.parse_additive()
        relational = {
            TokenType.EQ: "=",
            TokenType.NEQ: "<>",
            TokenType.LT: "<",
            TokenType.GT: ">",
            TokenType.LE: "<=",
            TokenType.GE: ">=",
        }
        while self.current().type in relational:
            op = self.advance().value
            right = self.parse_additive()
            left = ast.BinaryOpNode(line=left.line, column=left.column, op=op, left=left, right=right)
        return left

    def parse_additive(self) -> ast.Node:
        left = self.parse_multiplicative()
        while self.check(TokenType.PLUS) or self.check(TokenType.MINUS):
            op = self.advance().value
            right = self.parse_multiplicative()
            left = ast.BinaryOpNode(line=left.line, column=left.column, op=op, left=left, right=right)
        return left

    def parse_multiplicative(self) -> ast.Node:
        left = self.parse_unary()
        while (
            self.check(TokenType.STAR)
            or self.check(TokenType.SLASH)
            or self.check(TokenType.PERCENT)
        ):
            op = self.advance().value
            right = self.parse_unary()
            left = ast.BinaryOpNode(line=left.line, column=left.column, op=op, left=left, right=right)
        return left

    def parse_unary(self) -> ast.Node:
        if self.check(TokenType.MINUS):
            op = self.advance()
            operand = self.parse_unary()
            return ast.UnaryOpNode(line=op.line, column=op.column, op="-", operand=operand)
        if self.check_keyword("nao"):
            op = self.advance()
            operand = self.parse_unary()
            return ast.UnaryOpNode(line=op.line, column=op.column, op="nao", operand=operand)
        return self.parse_primary()

    def parse_primary(self) -> ast.Node:
        token = self.current()
        if token.type == TokenType.INTEGER:
            self.advance()
            return ast.LiteralNode(line=token.line, column=token.column, value=token.value, literal_type="inteiro")
        if token.type == TokenType.REAL:
            self.advance()
            return ast.LiteralNode(line=token.line, column=token.column, value=token.value, literal_type="real")
        if token.type == TokenType.STRING:
            self.advance()
            return ast.LiteralNode(line=token.line, column=token.column, value=token.value, literal_type="caractere")
        if token.type == TokenType.BOOLEAN:
            self.advance()
            return ast.LiteralNode(line=token.line, column=token.column, value=token.value, literal_type="logico")
        if token.type == TokenType.LPAREN:
            self.advance()
            expr = self.parse_expression()
            self.expect(TokenType.RPAREN, "Esperado ')' para fechar a expressão.")
            return expr
        if token.type == TokenType.IDENTIFIER:
            self.advance()
            if self.check(TokenType.LPAREN):
                return self.parse_call_after_name(token)
            if self.check(TokenType.LBRACKET):
                indices = self.parse_indices()
                return ast.SubscriptNode(line=token.line, column=token.column, name=token.value, indices=indices)
            return ast.VariableNode(line=token.line, column=token.column, name=token.value)
        raise ParseError(
            f"Expressão inválida: '{self._describe(token)}'.",
            token.line,
            token.column,
        )

    def parse_call_after_name(self, name_token: Token) -> ast.CallNode:
        self.expect(TokenType.LPAREN, "Esperado '('.")
        args: list = []
        if not self.check(TokenType.RPAREN):
            args.append(self.parse_expression())
            while self.check(TokenType.COMMA):
                self.advance()
                args.append(self.parse_expression())
        self.expect(TokenType.RPAREN, "Esperado ')' para fechar a chamada.")
        return ast.CallNode(line=name_token.line, column=name_token.column, name=name_token.value, args=args)
