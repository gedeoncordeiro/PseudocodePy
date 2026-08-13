# PseudocodePy

IDE educacional de **pseudocódigo em português**, compatível com a sintaxe do VisualG, desenvolvida do zero em **Python** para **Linux**.

O **PseudocodePy** permite escrever, executar e depurar algoritmos em pseudocódigo com um **interpretador próprio** — incluindo lexer, parser, AST e runtime — sem depender do VisualG, sem Windows e sem utilizar `exec()` ou `eval()`.

> **PseudocodePy é um projeto independente, desenvolvido por Gedeon Cordeiro, e não possui vínculo, afiliação, patrocínio ou endosso oficial do projeto VisualG/VisuAlg ou de seus autores.**

---

## O que é

O **PseudocodePy** é uma aplicação desktop completa desenvolvida com **PySide6**, que funciona como uma IDE de pseudocódigo inspirada em ambientes educacionais como o VisualG, porém com uma abordagem moderna e independente.

A aplicação oferece:

- Tema claro e escuro;
- Destaque de sintaxe;
- Depurador passo a passo;
- Painel de variáveis;
- Console interativo;
- Documentação integrada;
- Interpretador próprio;
- Suporte a projetos;
- Ferramentas voltadas ao ensino de lógica de programação.

Tudo desenvolvido com foco em **educação, simplicidade e execução nativa no Linux**, com interface em português-Brasil.

---

## Objetivo

O PseudocodePy foi criado principalmente para fins educacionais, com o objetivo de facilitar o ensino e a aprendizagem de **lógica de programação e algoritmos**.

### Principais objetivos

- Ensinar **lógica de programação** para iniciantes.
- Disponibilizar uma alternativa moderna para ambientes de pseudocódigo.
- Rodar nativamente no Linux.
- Permitir a execução de algoritmos `.alg` através de um interpretador próprio.
- Oferecer recursos de depuração para facilitar o aprendizado.
- Funcionar **offline** depois de instalado.
- Ser utilizado em escolas, cursos técnicos, universidades e estudos individuais.
- Incentivar o aprendizado através de uma ferramenta de código aberto.

---

## Recursos

### Editor

- Números de linha.
- Destaque de sintaxe.
- Destaque de parênteses.
- Autoindentação.
- Localizar e substituir.
- Ir para linha.
- Atalhos de teclado.
- Suporte a arquivos `.alg`.

### Interpretador próprio

O PseudocodePy possui um interpretador desenvolvido especificamente para a linguagem de pseudocódigo.

A arquitetura inclui:

- Lexer;
- Tokens;
- Parser;
- AST (*Abstract Syntax Tree*);
- Environment;
- Runtime;
- Sistema próprio de erros.

Entre os recursos suportados estão:

- Variáveis;
- Constantes;
- `leia`;
- `escreva`;
- `escreval`;
- Operadores aritméticos;
- Operadores relacionais;
- Operadores lógicos;
- Estruturas condicionais;
- `se`;
- `senao`;
- `enquanto`;
- `para`;
- `repita`;
- `escolha`;
- `caso`;
- Vetores;
- Matrizes;
- Funções;
- Procedimentos.

---

## Depurador

O PseudocodePy possui um sistema de depuração voltado especialmente para fins educacionais.

É possível:

- Executar algoritmos;
- Pausar a execução;
- Continuar a execução;
- Executar passo a passo;
- Criar breakpoints;
- Visualizar variáveis;
- Acompanhar a linha atualmente executada;
- Identificar erros durante a execução.

Esses recursos permitem que o estudante acompanhe **como o algoritmo é executado internamente**, facilitando a compreensão dos conceitos de lógica de programação.

---

## Console interativo

O console permite interação com o algoritmo durante sua execução.

A entrada de dados é realizada de forma assíncrona através de `QThread`, evitando que a interface gráfica fique bloqueada enquanto o algoritmo aguarda uma entrada do usuário.

---

## Tratamento de erros

O interpretador apresenta mensagens de erro amigáveis, procurando informar:

- Tipo do erro;
- Número da linha;
- Local aproximado do problema;
- Informações que podem ajudar o estudante a corrigir o algoritmo.

O objetivo é transformar os erros em uma ferramenta de aprendizagem, em vez de simplesmente apresentar mensagens técnicas difíceis de compreender.

---

## Interface

O PseudocodePy possui uma interface desenvolvida com **PySide6**, incluindo:

- Tema claro;
- Tema escuro;
- Ícones em SVG;
- Barra de ferramentas;
- Barra de status;
- Editor integrado;
- Console;
- Painel de variáveis;
- Painel de projetos;
- Documentação integrada.

Toda a interface é desenvolvida com foco em **usabilidade e acessibilidade para estudantes iniciantes**.

---

## Exemplos educacionais

O projeto acompanha **12 exemplos educacionais** prontos para utilização.

Os exemplos podem ser utilizados para demonstrar conceitos como:

- Variáveis;
- Entrada e saída;
- Operadores;
- Estruturas condicionais;
- Estruturas de repetição;
- Vetores;
- Matrizes;
- Funções;
- Procedimentos;
- Algoritmos básicos.

---

## Documentação integrada

O PseudocodePy possui documentação integrada através do menu **Ajuda**.

A documentação tem como objetivo auxiliar estudantes e professores durante a utilização da ferramenta, apresentando conceitos e exemplos da linguagem de pseudocódigo.

---

## Projetos

O PseudocodePy possui suporte a projetos através de arquivos `.pvg`.

A estrutura foi projetada para permitir futuras expansões, incluindo:

- Organização de arquivos;
- Configurações específicas do projeto;
- Exercícios;
- Atividades educacionais;
- Projetos de alunos.

---

## Configurações

As configurações da aplicação são persistentes e podem incluir:

- Tema;
- Fonte;
- Tamanho da fonte;
- Tabulação;
- Preferências do editor;
- Outras configurações da interface.

---

# Requisitos

- **Python 3.11 ou superior**
- Linux
- Bibliotecas necessárias do Qt
- `pip`
- Internet apenas durante a primeira instalação das dependências

Distribuições Linux inicialmente consideradas:

- Fedora;
- Ubuntu;
- Debian;
- Linux Mint;
- Zorin OS.

Após a instalação das dependências, o PseudocodePy pode funcionar **offline**.

---

# Instalação no Fedora

Instale os requisitos básicos:

```bash
sudo dnf install python3 python3-pip python3-devel
```

Clone o projeto:

```bash
git clone <URL_DO_REPOSITORIO>
cd PseudocodePy
```

Crie o ambiente virtual:

```bash
python3 -m venv .venv
```

Ative o ambiente:

```bash
source .venv/bin/activate
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

Execute:

```bash
python3 main.py
```

### Bibliotecas gráficas

O PySide6 normalmente funciona corretamente no Fedora.

Caso alguma biblioteca gráfica esteja ausente:

```bash
sudo dnf install qt6-qtbase qt6-qtsvg libxkbcommon-x11
```

---

# Instalação no Ubuntu / Debian / Linux Mint / Zorin OS

Atualize os repositórios:

```bash
sudo apt update
```

Instale os requisitos:

```bash
sudo apt install python3 python3-pip python3-venv python3-dev
```

Clone o projeto:

```bash
git clone <URL_DO_REPOSITORIO>
cd PseudocodePy
```

Crie o ambiente virtual:

```bash
python3 -m venv .venv
```

Ative:

```bash
source .venv/bin/activate
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

Execute:

```bash
python3 main.py
```

Caso alguma biblioteca gráfica esteja ausente:

```bash
sudo apt install libxkbcommon-x11-0 libegl1
```

---

# Execução

Entre no diretório do projeto:

```bash
cd PseudocodePy
```

Ative o ambiente virtual:

```bash
source .venv/bin/activate
```

Execute:

```bash
python3 main.py
```

---

# Como criar um algoritmo

1. Clique em **Arquivo → Novo** ou pressione `Ctrl+N`.
2. Escreva o pseudocódigo.
3. Salve através de **Arquivo → Salvar** ou `Ctrl+S`.
4. Utilize a extensão `.alg`.
5. Execute ou depure o algoritmo.

### Exemplo

```text
algoritmo "Primeiro Programa"

var
   nome: caractere
   idade: inteiro

inicio
   escreva("Digite seu nome: ")
   leia(nome)
   escreval("Olá, ", nome)

fimalgoritmo
```

---

# Como executar

### Executar

Pressione:

```text
F9
```

ou utilize o botão ▶ **Executar**.

### Parar

Pressione:

```text
Shift+F5
```

ou utilize o botão ⏹ **Parar**.

### Depurar

Pressione:

```text
F5
```

para iniciar a execução no modo de depuração.

### Passo a passo

Pressione:

```text
F10
```

para executar a próxima instrução.

### Breakpoint

Pressione:

```text
F8
```

ou clique na margem esquerda do editor para adicionar ou remover um breakpoint.

---

# Estrutura do projeto

```text
PseudocodePy/
├── main.py
├── requirements.txt
├── README.md
├── LICENSE
├── pseudocodepy.spec
├── build_linux.sh
├── pseudocodepy.desktop
│
├── app/
│   ├── ui/
│   │   ├── main_window.py
│   │   ├── editor.py
│   │   ├── console.py
│   │   ├── variable_panel.py
│   │   ├── documentation.py
│   │   ├── settings.py
│   │   ├── execution_worker.py
│   │   └── project_panel.py
│   │
│   ├── interpreter/
│   │   ├── lexer.py
│   │   ├── tokens.py
│   │   ├── parser.py
│   │   ├── ast_nodes.py
│   │   ├── interpreter.py
│   │   ├── environment.py
│   │   └── errors.py
│   │
│   ├── debugger/
│   │   ├── ...
│   │
│   ├── project/
│   │   ├── ...
│   │
│   └── utils/
│       ├── ...
│
├── examples/
│   ├── exemplo01.alg
│   ├── exemplo02.alg
│   └── ...
│
├── resources/
│   ├── icons/
│   │   └── *.svg
│   │
│   └── themes/
│       ├── light.qss
│       └── dark.qss
│
└── tests/
    ├── ...
```

---

# Arquitetura do interpretador

Uma das principais características do PseudocodePy é possuir um **interpretador próprio**, desenvolvido especificamente para a aplicação.

O processamento do código segue, de forma geral, o seguinte fluxo:

```text
Código-fonte
     │
     ▼
   Lexer
     │
     ▼
   Tokens
     │
     ▼
   Parser
     │
     ▼
     AST
     │
     ▼
 Interpreter
     │
     ▼
  Runtime
     │
     ▼
   Resultado
```

Essa arquitetura permite que o projeto evolua de forma independente e facilita a implementação de novos recursos da linguagem.

O PseudocodePy **não utiliza `exec()` ou `eval()` para executar os algoritmos**.

---

# Testes

Ative o ambiente virtual:

```bash
source .venv/bin/activate
```

Instale o Pytest:

```bash
pip install pytest
```

Execute os testes:

```bash
pytest tests/
```

---

# Geração do executável Linux

O projeto utiliza **PyInstaller** para gerar uma versão distribuível da aplicação.

Execute:

```bash
./build_linux.sh
```

Ou faça o processo manualmente:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install pyinstaller
pyinstaller --clean pseudocodepy.spec
```

O resultado esperado será:

```text
dist/
└── PseudocodePy/
    └── PseudocodePy
```

Execute:

```bash
./dist/PseudocodePy/PseudocodePy
```

---

# Instalação no menu de aplicativos

Depois de gerar o executável, a pasta pode ser instalada em `/opt`:

```bash
sudo cp -r dist/PseudocodePy /opt/PseudocodePy
```

Copie o arquivo `.desktop`:

```bash
cp pseudocodepy.desktop ~/.local/share/applications/pseudocodepy.desktop
```

Ou, para instalação global:

```bash
sudo cp pseudocodepy.desktop /usr/share/applications/
```

Atualize o banco de dados de aplicativos:

```bash
update-desktop-database ~/.local/share/applications 2>/dev/null || true
```

Caso necessário, ajuste os caminhos `Exec` e `Icon` no arquivo:

```text
pseudocodepy.desktop
```

---

# Contribuindo

Contribuições são bem-vindas.

Para contribuir:

1. Faça um *fork* do projeto.
2. Clone o seu fork.
3. Crie uma nova branch.
4. Faça suas alterações.
5. Adicione ou atualize os testes quando necessário.
6. Execute a suíte de testes.
7. Envie um *pull request*.

Exemplo:

```bash
git checkout -b minha-melhoria
```

Execute os testes:

```bash
pytest tests/
```

Depois, envie suas alterações para análise.

---

# Possíveis evoluções

O projeto está em desenvolvimento e pode receber novos recursos, incluindo:

- Mais idiomas na interface;
- Sistema de tradução internacionalizado;
- Condições em breakpoints;
- *Watchpoints*;
- Paletas de cores configuráveis;
- Perfis de exercícios;
- Perfis de provas;
- Ferramentas para professores;
- Sistema de atividades educacionais;
- Suporte a entrada e saída em arquivos;
- Mais estruturas da linguagem;
- Melhorias no depurador;
- Mais exemplos educacionais;
- Sistema de plugins;
- Integração com materiais didáticos;
- Empacotamento para diferentes distribuições Linux.

---

# Público-alvo

O PseudocodePy foi pensado principalmente para:

- Estudantes do ensino médio;
- Estudantes de cursos técnicos;
- Estudantes de graduação;
- Professores de programação;
- Professores de informática;
- Instituições de ensino;
- Cursos de lógica de programação;
- Pessoas iniciantes em programação.

A proposta é proporcionar um ambiente simples e visual para que o estudante possa compreender **algoritmos, estruturas de controle, variáveis, funções e fundamentos da programação** antes de avançar para linguagens de programação mais complexas.

---

# Independência do projeto

O PseudocodePy é um projeto independente desenvolvido do zero em Python.

Embora tenha como objetivo oferecer compatibilidade com a sintaxe e conceitos utilizados pelo VisualG, o PseudocodePy possui:

- Código próprio;
- Interpretador próprio;
- Lexer próprio;
- Parser próprio;
- AST própria;
- Runtime próprio;
- Interface própria;
- Sistema de depuração próprio.

O projeto **não depende do VisualG para executar algoritmos**.

> **PseudocodePy is an independent project developed from scratch by Gedeon Cordeiro. It is not affiliated with, endorsed by, sponsored by, or officially associated with the original VisualG/VisuAlg project or its authors.**

---

# Licença

O PseudocodePy é distribuído sob a licença **MIT**.

Consulte o arquivo:

```text
LICENSE
```

para obter o texto completo da licença e suas condições.

---

# Autor

**Gedeon Cordeiro**

**Initial Developer and Original Author**

Projeto iniciado em **2026**.

---

## PseudocodePy

**Um ambiente moderno, livre e educacional para aprender lógica de programação através do pseudocódigo.**

> Escreva. Execute. Depure. Aprenda.