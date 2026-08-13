"""Documentação integrada do PseudocodePy (Ajuda).

Conteúdo escrito em português-Brasil, voltado para iniciantes em lógica de
programação.
"""

from __future__ import annotations

from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QSplitter,
    QTextBrowser,
    QTreeWidget,
    QTreeWidgetItem,
)

from app.utils.helpers import examples_dir


def _page(title: str, body: str) -> str:
    return (
        "<html><head><meta charset='utf-8'><style>"
        "body { font-family: sans-serif; font-size: 14px; padding: 16px; }"
        "h1 { color: #569cd6; } h2 { color: #4ec9b0; }"
        "pre { background: #1e1e1e; color: #d4d4d4; padding: 10px; border-radius: 4px; }"
        "code { background: #2d2d2d; padding: 1px 4px; border-radius: 3px; }"
        "</style></head><body>"
        f"<h1>{title}</h1>{body}</body></html>"
    )


_TOPICS: list[tuple[str, str]] = [
    (
        "Introdução",
        _page(
            "Introdução",
            """
<p>O <b>PseudocodePy</b> é um ambiente para aprender lógica de programação usando
pseudocódigo em português, no estilo do VisualG.</p>

<p>Um algoritmo é uma sequência de passos para resolver um problema. No PseudocodePy,
todo algoritmo tem esta estrutura:</p>

<pre>
algoritmo "Nome do Programa"

var
   // declaração de variáveis

inicio
   // instruções

fimalgoritmo
</pre>

<h2>Como executar</h2>
<p>Depois de escrever seu algoritmo, clique em <b>Executar</b> (barra de
ferramentas) ou pressione <code>F9</code>. A saída aparece no console.</p>

<h2>Depurar</h2>
<p>Use <b>Depurar</b> (<code>F5</code>) para executar passo a passo, visualizar
as variáveis e usar breakpoints. Clique na margem esquerda do editor para
adicionar um breakpoint.</p>
""",
        ),
    ),
    (
        "Variáveis",
        _page(
            "Variáveis",
            """
<p>Variáveis guardam valores na memória. Antes de usar, você deve declará-las
na seção <code>var</code>, informando o tipo.</p>

<h2>Tipos de dados</h2>
<pre>
idade: inteiro      // números inteiros (0, -3, 42)
altura: real        // números com casas decimais (1.75)
nome: caractere     // textos ("João", "Olá mundo")
aprovado: logico    // verdadeiro ou falso
</pre>

<h2>Atribuição</h2>
<p>Para dar um valor a uma variável use <code>&lt;-</code> (seta):</p>
<pre>
idade &lt;- 20
nome &lt;- "João"
altura &lt;- 1.75
aprovado &lt;- verdadeiro
</pre>

<p>Também é possível atribuir o resultado de uma expressão:</p>
<pre>
media &lt;- (nota1 + nota2) / 2
</pre>

<h2>Valores lógicos</h2>
<p>As palavras <code>verdadeiro</code> e <code>falso</code> representam os
valores do tipo lógico.</p>
""",
        ),
    ),
    (
        "Entrada e saída",
        _page(
            "Entrada e saída",
            """
<h2>Saída: escreva e escreval</h2>
<p><code>escreva</code> escreve sem pular linha; <code>escreval</code> pula a
linha no final:</p>
<pre>
escreva("Digite seu nome: ")
escreval("Olá, mundo!")
escreval("Nome: ", nome, " Idade: ", idade)
</pre>

<h2>Entrada: leia</h2>
<p><code>leia</code> lê um valor digitado pelo usuário no console e guarda em
uma variável:</p>
<pre>
escreva("Digite sua idade: ")
leia(idade)
</pre>

<p>O valor digitado é convertido para o tipo da variável. Se a conversão falhar,
o PseudocodePy mostra um erro amigável.</p>
""",
        ),
    ),
    (
        "Operadores",
        _page(
            "Operadores",
            """
<h2>Matemáticos</h2>
<pre>
+   adição            a + b
-   subtração         a - b
*   multiplicação     a * b
/   divisão real      a / b      (resulta em real)
%   resto da divisão  a % b
</pre>

<h2>Relacionais (comparações)</h2>
<pre>
=   igual            a = b
&lt;&gt;  diferente        a &lt;&gt; b
&lt;   menor            a &lt; b
&gt;   maior            a &gt; b
&lt;=  menor ou igual   a &lt;= b
&gt;=  maior ou igual   a &gt;= b
</pre>

<h2>Lógicos</h2>
<pre>
e    E lógico (e)        aprovado e presente
ou   OU lógico (ou)      aprovado ou nota &gt; 7
nao  NÃO lógico (não)    nao aprovado
</pre>

<h2>Precedência</h2>
<p>Da maior para a menor prioridade: <code>nao</code>, multiplicação
(<code>* / %</code>), adição (<code>+ -</code>), comparações, <code>e</code>,
<code>ou</code>. Use parênteses para deixar claro:</p>
<pre>
media &lt;- (nota1 + nota2) / 2
</pre>

<h2>Texto</h2>
<p>O operador <code>+</code> também junta textos: <code>"Total: " + 10</code>
resulta em <code>Total: 10</code>.</p>
""",
        ),
    ),
    (
        "Condições",
        _page(
            "Condições (se...entao...senao)",
            """
<p>O comando <code>se</code> decide o que fazer com base em uma condição
lógica:</p>

<pre>
se idade &gt;= 18 entao
   escreval("Maior de idade")
senao
   escreval("Menor de idade")
fimse
</pre>

<p>A parte <code>senao</code> é opcional:</p>
<pre>
se nota &gt;= 7 entao
   escreval("Aprovado")
fimse
</pre>

<h2>Condições aninhadas</h2>
<pre>
se idade &lt; 12 entao
   escreval("Criança")
senao
   se idade &lt; 18 entao
      escreval("Adolescente")
   senao
      escreval("Adulto")
   fimse
fimse
</pre>

<h2>Escolha / caso</h2>
<pre>
escolha opcao
   caso 1
      escreval("Cadastrar")
   caso 2
      escreval("Consultar")
   outrocaso
      escreval("Opção inválida")
fimescolha
</pre>
""",
        ),
    ),
    (
        "Repetições",
        _page(
            "Repetições (laços)",
            """
<h2>Enquanto</h2>
<p>Repete <b>enquanto</b> a condição for verdadeira (pode não executar):</p>
<pre>
contador &lt;- 1
enquanto contador &lt;= 5 faca
   escreval(contador)
   contador &lt;- contador + 1
fimenquanto
</pre>

<h2>Para</h2>
<p>Repete um número conhecido de vezes:</p>
<pre>
para i de 1 ate 10 faca
   escreval(i)
fimpara

// com passo
para i de 10 ate 2 passo -2 faca
   escreval(i)
fimpara
</pre>

<h2>Repita...ate</h2>
<p>Executa pelo menos uma vez e repete <b>até</b> a condição ser verdadeira:</p>
<pre>
repita
   escreva("Digite um número positivo: ")
   leia(numero)
ate numero &gt; 0
</pre>
""",
        ),
    ),
    (
        "Vetores",
        _page(
            "Vetores",
            """
<p>Um vetor é uma coleção de valores do mesmo tipo, acessados por um índice.
No PseudocodePy o índice costuma começar em 1.</p>

<h2>Declaração</h2>
<pre>
numeros: vetor[1..5] de inteiro
</pre>

<h2>Uso</h2>
<pre>
numeros[1] &lt;- 10
numeros[2] &lt;- 20
escreval(numeros[1])

para i de 1 ate 5 faca
   escreval(numeros[i])
fimpara
</pre>

<p>O índice deve estar dentro dos limites declarados; caso contrário o programa
mostra um erro amigável.</p>
""",
        ),
    ),
    (
        "Matrizes",
        _page(
            "Matrizes",
            """
<p>Uma matriz é um vetor com duas (ou mais) dimensões. Acessamos os elementos
com dois índices separados por vírgula.</p>

<h2>Declaração</h2>
<pre>
matriz: vetor[1..3,1..3] de inteiro
</pre>

<h2>Uso</h2>
<pre>
matriz[1,1] &lt;- 10
matriz[2,3] &lt;- 7

para linha de 1 ate 3 faca
   para coluna de 1 ate 3 faca
      matriz[linha, coluna] &lt;- linha * coluna
   fimpara
fimpara
</pre>
""",
        ),
    ),
    (
        "Funções e procedimentos",
        _page(
            "Funções e procedimentos",
            """
<h2>Função</h2>
<p>Uma função calcula e retorna um valor com <code>retorne</code>:</p>
<pre>
funcao somar(a, b: inteiro): inteiro
inicio
   retorne a + b
fimfuncao
</pre>
<p>Uso: <code>escreval(somar(3, 4))</code>.</p>

<h2>Procedimento</h2>
<p>Um procedimento executa ações sem retornar valor:</p>
<pre>
procedimento saudacao(nome: caractere)
inicio
   escreval("Olá, ", nome)
fimprocedimento
</pre>
<p>Uso: <code>saudacao("Maria")</code>.</p>

<h2>Local de declaração</h2>
<p>Funções e procedimentos podem ser declarados antes de <code>inicio</code>
ou após <code>fimalgoritmo</code>. Eles podem ter variáveis locais na seção
<code>var</code> interna.</p>
""",
        ),
    ),
    (
        "Exemplos",
        _page(
            "Exemplos",
            f"""
<p>Na pasta <b>Exemplos</b> (painel esquerdo) você encontra algoritmos prontos
para estudar:</p>
<pre>
01_ola_mundo.alg
02_variaveis.alg
03_entrada_saida.alg
04_operacoes.alg
05_condicional.alg
06_enquanto.alg
07_para.alg
08_repita.alg
09_vetor.alg
10_matriz.alg
11_funcao.alg
12_caso.alg
</pre>
<p>Os arquivos ficam em: <code>{examples_dir()}</code></p>
""",
        ),
    ),
]


class DocumentationDialog(QDialog):
    """Janela de documentação com árvore de tópicos à esquerda."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Ajuda - PseudocodePy")
        self.resize(760, 560)

        self._tree = QTreeWidget()
        self._tree.setHeaderHidden(True)
        self._tree.setMaximumWidth(260)

        self._browser = QTextBrowser()
        self._browser.setOpenExternalLinks(True)

        splitter = QSplitter()
        splitter.addWidget(self._tree)
        splitter.addWidget(self._browser)
        splitter.setStretchFactor(1, 1)

        layout = QHBoxLayout(self)
        layout.addWidget(splitter)

        self._items: list[QTreeWidgetItem] = []
        for title, html in _TOPICS:
            item = QTreeWidgetItem([title])
            item.setData(0, 0x0100, html)  # Qt.UserRole
            self._tree.addTopLevelItem(item)
            self._items.append(item)

        self._tree.currentItemChanged.connect(self._show_topic)
        self._tree.setCurrentItem(self._items[0])

    def _show_topic(self, current: QTreeWidgetItem, _previous=None) -> None:
        if current is not None:
            html = current.data(0, 0x0100)
            self._browser.setHtml(html)
