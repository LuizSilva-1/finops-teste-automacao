# 🎭 Modo Demo - Ver Antes de Provisionar

## 🚀 Início Rápido (SEM provisionar nada!)

Quer ver a ferramenta funcionando **ANTES** de provisionar qualquer recurso na AWS? Use o modo demo:

```bash
cd /home/lix/ferramentaFinops
./scripts/start_demo.sh
```

Abra seu navegador em: **http://localhost:8000**

### O que você verá:
- ✅ Dashboard completo e funcional
- ✅ Gráficos de custos
- ✅ Lista de eventos de recursos
- ✅ Alertas de custo
- ✅ Recomendações de otimização
- ✅ API REST completa com docs interativa

### Custo:
**$0.00** - Roda totalmente local, sem AWS!

---

## 📊 O que o Modo Demo Mostra

### Dashboard Principal
- Custo mensal atual: $4,287.50
- Previsão fim do mês: $6,850.00
- Eventos nas últimas 24h: 127
- Economia potencial: $1,240.00/mês

### Top 5 Serviços por Custo
1. Amazon EC2: $1,850.25
2. Amazon RDS: $1,203.80
3. Amazon S3: $775.50
4. AWS Lambda: $328.45
5. Amazon DynamoDB: $129.50

### Alertas Ativos
- 🔥 Custo diário elevado ($285.50)
- 📈 Previsão acima do orçamento

### Recomendações de Otimização
- Rightsizing EC2: -$126.50/mês
- Reserved Instances: -$485.00/mês
- RDS Storage: -$328.00/mês
- Elastic IPs não usados: -$108.00/mês
- S3 Lifecycle: -$192.50/mês

---

## 🔗 Endpoints da API Demo

Todos funcionam localmente sem AWS:

```bash
# Overview do dashboard
curl http://localhost:8000/api/v1/dashboard/overview

# Lista eventos
curl http://localhost:8000/api/v1/events?limit=10

# Custos diários
curl http://localhost:8000/api/v1/costs/daily

# Custos mensais
curl http://localhost:8000/api/v1/costs/monthly

# Alertas
curl http://localhost:8000/api/v1/costs/alerts

# Recomendações
curl http://localhost:8000/api/v1/costs/optimizations
```

### Documentação Interativa
Acesse: **http://localhost:8000/docs**

Você pode testar todos os endpoints direto no navegador!

---

## 🎯 Próximos Passos

Depois de ver o demo e gostar da ferramenta:

### 1. Configure AWS (se quiser usar dados reais)
```bash
aws configure
```

### 2. Deploy da Infraestrutura
```bash
cd infrastructure/terraform
terraform init
terraform plan
terraform apply
```

**Custo**: $2-15/mês (veja [COST_ANALYSIS.md](COST_ANALYSIS.md))

### 3. Use API com Dados Reais
```bash
cd backend
source ../venv/bin/activate
python -m uvicorn api.main:app --reload
```

---

## 💡 Diferenças: Demo vs Real

| Recurso | Modo Demo | Modo Real |
|---------|-----------|-----------|
| **Dados** | Mockados | AWS Real |
| **Custo** | $0 | $2-15/mês |
| **Setup** | 1 comando | AWS + Terraform |
| **Credenciais** | Não precisa | AWS configure |
| **Infraestrutura** | Nenhuma | CloudTrail, Lambda, DynamoDB |
| **Uso** | Demonstração | Produção |

---

## ❓ FAQ

**P: Posso usar o modo demo para sempre?**  
R: Sim, mas você só verá dados mockados. Para análise real dos seus custos AWS, precisa conectar sua conta.

**P: O modo demo precisa de internet?**  
R: Não! Roda 100% local.

**P: Quantas pessoas podem acessar o demo?**  
R: Quantas quiser na sua rede local. Use `http://seu-ip:8000`.

**P: Posso customizar os dados do demo?**  
R: Sim! Edite `backend/demo_mode.py` e altere as variáveis `MOCK_*`.

**P: Como sei se estou no modo demo?**  
R: Há um badge laranja "🎭 MODO DEMONSTRAÇÃO" no topo da página.

---

## 🎨 Screenshots

O dashboard demo mostra:
- Cards com métricas principais
- Barras de progresso dos top serviços
- Tabela de eventos recentes
- Lista de alertas com ícones
- Cards de recomendações com economia

Tudo com design moderno em dark theme! 🌙

---

## 🔄 Alternando Entre Demo e Real

### Para Demo (sem AWS):
```bash
./scripts/start_demo.sh
```

### Para Produção (com AWS):
```bash
cd backend
source ../venv/bin/activate
python -m uvicorn api.main:app --reload
```

---

## ⚙️ Requisitos Mínimos

Para rodar o demo:
- ✅ Python 3.8+
- ✅ 50 MB de espaço em disco
- ✅ Navegador web moderno

Não precisa:
- ❌ AWS CLI
- ❌ Credenciais AWS
- ❌ Terraform
- ❌ Docker
- ❌ Internet

---

## 🎉 Comece Agora!

```bash
cd /home/lix/ferramentaFinops
./scripts/start_demo.sh
```

Abra: **http://localhost:8000** 🚀
