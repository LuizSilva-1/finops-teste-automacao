#!/bin/bash

# Script para rodar demo local SEM provisionar nada na AWS

echo ""
echo "=============================================="
echo "🎭 FinOps AWS - MODO DEMONSTRAÇÃO"
echo "=============================================="
echo ""
echo "Este modo permite visualizar a ferramenta"
echo "SEM provisionar nada na AWS (sem custos!)"
echo ""

# Cores
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Verifica Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 não encontrado. Por favor instale Python 3.8+"
    exit 1
fi

echo -e "${GREEN}✓${NC} Python encontrado"

# Cria venv se não existir
if [ ! -d "venv" ]; then
    echo -e "\n${YELLOW}Criando ambiente virtual...${NC}"
    python3 -m venv venv
fi

# Ativa venv
echo -e "${GREEN}✓${NC} Ativando ambiente virtual..."
source venv/bin/activate

# Instala dependências mínimas para demo
echo -e "\n${YELLOW}Instalando dependências...${NC}"
pip install -q --upgrade pip
pip install -q fastapi uvicorn

echo -e "${GREEN}✓${NC} Dependências instaladas"

# Inicia servidor demo
echo ""
echo "=============================================="
echo -e "${BLUE}🚀 Iniciando servidor demo...${NC}"
echo "=============================================="
echo ""
echo -e "${GREEN}📊 Dashboard:${NC}     http://localhost:8000"
echo -e "${GREEN}📚 API Docs:${NC}      http://localhost:8000/docs"
echo -e "${GREEN}🔗 Endpoints:${NC}     http://localhost:8000/api/v1/"
echo ""
echo -e "${YELLOW}⚠️  Modo Demo - Dados Mockados!${NC}"
echo ""
echo "Pressione Ctrl+C para parar o servidor"
echo "=============================================="
echo ""

cd backend
python3 demo_mode.py
