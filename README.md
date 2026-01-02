# Ferramenta FinOps AWS

## Visão Geral
Ferramenta completa de FinOps para monitoramento, rastreamento e otimização de custos na AWS.

## Funcionalidades

### 1. Event Tracking
- Captura de eventos de criação/modificação/exclusão de recursos
- Integração com CloudTrail e EventBridge
- Auditoria completa de ações

### 2. Cost Management
- Análise de custos em tempo real
- Alertas de orçamento
- Projeções de custos
- Relatórios detalhados por serviço/tag/região

### 3. Resource Inventory
- Inventário completo de recursos
- Rastreamento de tags
- Identificação de recursos não utilizados
- Análise de conformidade

### 4. Otimização
- Recomendações de economia (Reserved Instances, Savings Plans)
- Detecção de recursos ociosos
- Rightsizing de instâncias
- Análise de utilização

### 5. Segurança
- IAM roles com princípio de menor privilégio
- Criptografia de dados em trânsito e em repouso
- Auditoria de acessos
- Compliance com boas práticas AWS

## Arquitetura

```
┌─────────────────────────────────────────────────────┐
│                    AWS Account                       │
│                                                      │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐         │
│  │CloudTrail│  │EventBridge│ │  Config  │         │
│  └────┬─────┘  └─────┬─────┘  └────┬─────┘         │
│       │              │             │               │
│       └──────────────┼─────────────┘               │
│                      │                             │
│              ┌───────▼────────┐                    │
│              │  Lambda        │                    │
│              │  Processor     │                    │
│              └───────┬────────┘                    │
│                      │                             │
│              ┌───────▼────────┐                    │
│              │   DynamoDB     │                    │
│              └────────────────┘                    │
└─────────────────────────────────────────────────────┘
                      │
              ┌───────▼────────┐
              │  API Backend   │
              │   (FastAPI)    │
              └───────┬────────┘
                      │
              ┌───────▼────────┐
              │   Dashboard    │
              │   (React/Vue)  │
              └────────────────┘
```

## Estrutura do Projeto

```
ferramentaFinops/
├── backend/
│   ├── api/              # FastAPI endpoints
│   ├── services/         # Serviços AWS
│   ├── models/           # Modelos de dados
│   ├── utils/            # Utilitários
│   └── config/           # Configurações
├── lambdas/
│   ├── event_processor/  # Processa eventos CloudTrail
│   ├── cost_analyzer/    # Análise de custos
│   └── resource_scanner/ # Scanner de recursos
├── infrastructure/
│   └── terraform/        # IaC para deploy
├── frontend/             # Dashboard web
├── scripts/              # Scripts de setup
└── docs/                 # Documentação
```

## Instalação

### Pré-requisitos
- Python 3.11+
- AWS CLI configurado
- Terraform (para infraestrutura)
- Node.js 18+ (para frontend)

### Setup

1. Clone o repositório
2. Configure as credenciais AWS
3. Execute o script de setup:
```bash
./scripts/setup.sh
```

## Uso

### Iniciar Backend
```bash
cd backend
python -m uvicorn api.main:app --reload
```

### Deploy Lambda Functions
```bash
cd infrastructure/terraform
terraform init
terraform apply
```

## Segurança

### IAM Policies
- Permissões mínimas necessárias
- Roles específicas por função
- MFA recomendado

### Dados
- Criptografia em trânsito (TLS 1.3)
- Criptografia em repouso (KMS)
- Logs auditáveis

## Licença
MIT
