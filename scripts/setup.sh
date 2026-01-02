#!/bin/bash

# Script de setup da Ferramenta FinOps AWS

set -e

echo "==================================="
echo "FinOps AWS - Setup"
echo "==================================="

# Cores
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Verifica Python
echo -e "\n${YELLOW}Verificando Python...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Python 3 não encontrado. Por favor instale Python 3.11+${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo -e "${GREEN}Python $PYTHON_VERSION encontrado${NC}"

# Verifica AWS CLI
echo -e "\n${YELLOW}Verificando AWS CLI...${NC}"
if ! command -v aws &> /dev/null; then
    echo -e "${RED}AWS CLI não encontrado. Por favor instale AWS CLI${NC}"
    exit 1
fi

AWS_VERSION=$(aws --version)
echo -e "${GREEN}$AWS_VERSION encontrado${NC}"

# Verifica credenciais AWS
# Detecta profile AWS
AWS_PROFILE="${1:-labfinops}"
echo -e "\n${YELLOW}Usando AWS Profile: ${YELLOW}${AWS_PROFILE}${NC}"

echo -e "\n${YELLOW}Verificando credenciais AWS...${NC}"
if ! aws sts get-caller-identity --profile "$AWS_PROFILE" &> /dev/null; then
    echo -e "${RED}Perfil AWS '$AWS_PROFILE' não encontrado ou sem credenciais válidas${NC}"
    echo -e "${YELLOW}Execute: aws configure --profile $AWS_PROFILE${NC}"
    exit 1
fi

AWS_ACCOUNT=$(aws sts get-caller-identity --profile "$AWS_PROFILE" --query Account --output text)
AWS_USER=$(aws sts get-caller-identity --profile "$AWS_PROFILE" --query Arn --output text)
echo -e "${GREEN}Conectado como: $AWS_USER${NC}"
echo -e "${GREEN}Account ID: $AWS_ACCOUNT${NC}"

# Cria ambiente virtual Python
echo -e "\n${YELLOW}Criando ambiente virtual...${NC}"
python3 -m venv venv
source venv/bin/activate

# Instala dependências
echo -e "\n${YELLOW}Instalando dependências Python...${NC}"
pip install --upgrade pip
pip install -r requirements.txt

echo -e "${GREEN}Dependências instaladas${NC}"

# Cria arquivo .env se não existir
if [ ! -f .env ]; then
    echo -e "\n${YELLOW}Criando arquivo .env...${NC}"
    cp .env.example .env
    
    # Atualiza com Account ID
    sed -i "s/your-account-id/$AWS_ACCOUNT/g" .env
    
    # Atualiza com o profile AWS
    sed -i "s/^AWS_PROFILE=.*/AWS_PROFILE=$AWS_PROFILE/g" .env
    
    # Gera secret key
    SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
    sed -i "s/your-secret-key-change-in-production/$SECRET_KEY/g" .env
    
    echo -e "${GREEN}Arquivo .env criado${NC}"
    echo -e "${YELLOW}AWS Profile configurado: $AWS_PROFILE${NC}"
    echo -e "${YELLOW}Por favor, revise e atualize o arquivo .env conforme necessário${NC}"
else
    # Atualiza profile em arquivo .env existente
    sed -i "s/^AWS_PROFILE=.*/AWS_PROFILE=$AWS_PROFILE/g" .env
    echo -e "${GREEN}Arquivo .env atualizado com profile: $AWS_PROFILE${NC}"
fi

# Prepara Lambda package
echo -e "\n${YELLOW}Preparando Lambda package...${NC}"
cd lambdas/event_processor
zip -r ../event_processor.zip handler.py
cd ../..
echo -e "${GREEN}Lambda package criado${NC}"

# Verifica Terraform
echo -e "\n${YELLOW}Verificando Terraform...${NC}"
if ! command -v terraform &> /dev/null; then
    echo -e "${YELLOW}Terraform não encontrado. Pulando deploy da infraestrutura.${NC}"
    echo -e "${YELLOW}Para instalar: https://www.terraform.io/downloads${NC}"
else
    TERRAFORM_VERSION=$(terraform --version | head -n1)
    echo -e "${GREEN}$TERRAFORM_VERSION encontrado${NC}"
    
    read -p "Deseja fazer deploy da infraestrutura agora? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        cd infrastructure/terraform
        
        echo -e "\n${YELLOW}Inicializando Terraform...${NC}"
        terraform init
        
        echo -e "\n${YELLOW}Planejando deploy...${NC}"
        terraform plan
        
        read -p "Confirma o deploy? (y/n) " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            terraform apply -auto-approve
            echo -e "${GREEN}Infraestrutura deployada com sucesso!${NC}"
        fi
        
        cd ../..
    fi
fi

echo -e "\n${GREEN}==================================="
echo "Setup concluído!"
echo "===================================${NC}"
echo -e "\nPara iniciar o backend:"
echo -e "  ${YELLOW}source venv/bin/activate${NC}"
echo -e "  ${YELLOW}cd backend${NC}"
echo -e "  ${YELLOW}python -m uvicorn api.main:app --reload${NC}"
echo -e "\nAPI estará disponível em: ${GREEN}http://localhost:8000${NC}"
echo -e "Documentação: ${GREEN}http://localhost:8000/docs${NC}"
