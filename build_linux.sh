#!/usr/bin/env bash
# ============================================================================
# Constrói o executável Linux do PseudocodePy usando PyInstaller.
#
# Uso:
#   chmod +x build_linux.sh
#   ./build_linux.sh
#
# Resultado: dist/PseudocodePy/PseudocodePy
# ============================================================================
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

echo "==> PseudocodePy - build Linux"
echo ""

echo "==> 1/4 Criando ambiente virtual (.venv)..."
if [ ! -d ".venv" ]; then
    python3 -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate

echo "==> 2/4 Atualizando pip e instalando dependências..."
python -m pip install --upgrade pip
pip install -r requirements.txt

echo "==> 3/4 Instalando PyInstaller..."
pip install pyinstaller

echo "==> 4/4 Gerando o executável..."
pyinstaller --clean pseudocodepy.spec

echo ""
echo "Concluído!"
echo "Executável: dist/PseudocodePy/PseudocodePy"
echo "Teste com:  ./dist/PseudocodePy/PseudocodePy"
