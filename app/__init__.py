"""Pacote principal do PseudocodePy.

Separado em submódulos bem definidos:

- app.ui          -> interface gráfica (PySide6)
- app.interpreter -> interpretador próprio de pseudocódigo (lexer, parser, AST, runtime)
- app.debugger    -> controle de execução, breakpoints e estados
- app.project     -> gerenciamento de projetos
- app.utils       -> constantes, configurações e utilitários
"""

__version__ = "1.0.0"
