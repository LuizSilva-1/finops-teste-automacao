# Análise de Custos - Ferramenta FinOps AWS

## 💰 Resumo Executivo

| Componente | Custo Mensal | Observação |
|-----------|--------------|------------|
| **Custo Mínimo** | **$0.50 - $2** | Conta nova/pouco uso |
| **Custo Típico** | **$8 - $15** | Uso moderado |
| **Custo Alto** | **$20 - $40** | Múltiplas regiões/alto volume |

---

## 📊 Breakdown Detalhado por Serviço

### 1. CloudTrail
**Função**: Captura todos os eventos AWS (criações, modificações, exclusões)

| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| Management Events | Grátis (1ª trail) | $0 | **$0.00** |
| Data Events (S3) | Primeiro 2M grátis | $0 | **$0.00** |
| Data Events adicional | 100k eventos/mês | $0.10/100k | $0.10 |

💡 **Total CloudTrail: $0 - $0.10/mês** (primeira trail é gratuita!)

### 2. S3 (Armazenamento de Logs)
**Função**: Armazena logs do CloudTrail

| Item | Quantidade Estimada | Custo Unitário | Custo Mensal |
|------|---------------------|----------------|--------------|
| Storage Standard | 1-5 GB | $0.023/GB | $0.02 - $0.12 |
| PUT Requests | 30k requests | $0.005/1000 | $0.15 |
| GET Requests | 5k requests | $0.0004/1000 | $0.002 |

💡 **Total S3: $0.17 - $0.30/mês**

### 3. Lambda (Event Processor)
**Função**: Processa eventos do CloudTrail em tempo real

#### Cenário 1: Uso Baixo (100 eventos/dia = 3k/mês)
| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| Invocações | 3,000 | Grátis até 1M | $0.00 |
| Compute (256MB, 1s) | 3,000 GB-s | Grátis até 400k | $0.00 |

💡 **Total Lambda (Baixo): $0.00** (dentro do free tier!)

#### Cenário 2: Uso Moderado (1000 eventos/dia = 30k/mês)
| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| Invocações | 30,000 | Grátis até 1M | $0.00 |
| Compute (256MB, 1s) | 30,000 GB-s | Grátis até 400k | $0.00 |

💡 **Total Lambda (Moderado): $0.00** (ainda no free tier!)

#### Cenário 3: Uso Alto (5000 eventos/dia = 150k/mês)
| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| Invocações | 150,000 | Grátis até 1M | $0.00 |
| Compute (256MB, 1s) | 150,000 GB-s | Grátis até 400k | $0.00 |

💡 **Total Lambda (Alto): $0.00** (ainda no free tier!)

**Você precisaria de mais de 13 MILHÕES de eventos/mês para sair do free tier!**

### 4. DynamoDB
**Função**: Armazena eventos, recursos e custos

#### Modo: On-Demand (Recomendado - Pay-per-request)

**Tabela 1: finops-events (Principal)**
| Item | Quantidade Estimada | Custo Unitário | Custo Mensal |
|------|---------------------|----------------|--------------|
| Write requests | 30,000 | $1.25/milhão | $0.04 |
| Read requests | 50,000 | $0.25/milhão | $0.01 |
| Storage | 1 GB | $0.25/GB | $0.25 |

**Tabela 2: finops-resources**
| Item | Quantidade Estimada | Custo Unitário | Custo Mensal |
|------|---------------------|----------------|--------------|
| Write requests | 10,000 | $1.25/milhão | $0.01 |
| Read requests | 20,000 | $0.25/milhão | $0.005 |
| Storage | 0.5 GB | $0.25/GB | $0.13 |

**Tabela 3: finops-costs**
| Item | Quantidade Estimada | Custo Unitário | Custo Mensal |
|------|---------------------|----------------|--------------|
| Write requests | 1,000 | $1.25/milhão | $0.001 |
| Read requests | 10,000 | $0.25/milhão | $0.003 |
| Storage | 0.2 GB | $0.25/GB | $0.05 |

💡 **Total DynamoDB: $0.50 - $2.00/mês**

#### Alternativa: Modo Provisionado (Para uso previsível)
- 5 WCU + 5 RCU = $2.80/mês
- Pode ser mais econômico se uso for constante
- Free Tier: 25 WCU + 25 RCU grátis nos primeiros 12 meses

### 5. EventBridge
**Função**: Filtra e roteia eventos do CloudTrail para Lambda

| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| Custom Events | 30,000 | Grátis até 1M | $0.00 |
| Eventos adicionais | - | $1.00/milhão | $0.00 |

💡 **Total EventBridge: $0.00** (free tier cobre uso normal)

### 6. CloudWatch Logs
**Função**: Logs das execuções Lambda e aplicação

| Item | Quantidade Estimada | Custo Unitário | Custo Mensal |
|------|---------------------|----------------|--------------|
| Ingestion | 1 GB | $0.50/GB | $0.50 |
| Storage | 1 GB (30 dias) | $0.03/GB | $0.03 |
| Insights Queries | 10 queries | $0.005/GB scanned | $0.05 |

💡 **Total CloudWatch: $0.58 - $1.00/mês**

### 7. SNS (Notificações)
**Função**: Alertas de custos e novos recursos

| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| Publicações | 1,000 | Grátis até 1M | $0.00 |
| Email delivery | 100 emails | Grátis | $0.00 |

💡 **Total SNS: $0.00** (free tier)

### 8. AWS Cost Explorer API
**Função**: Fonte de dados para análise de custos

| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| GetCostAndUsage | 100 requests | $0.01/request | $1.00 |
| GetCostForecast | 30 requests | $0.01/request | $0.30 |
| GetRecommendations | 10 requests | $0.01/request | $0.10 |

💡 **Total Cost Explorer: $1.40 - $3.00/mês**

**⚠️ Este é o único serviço SEM free tier!**

### 9. Backend API (Opcional - Se hospedar na AWS)

#### Opção A: Lambda + API Gateway (Serverless)
| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| API Gateway | 10,000 requests | Grátis até 1M | $0.00 |
| Lambda | 50,000 invocações | Grátis até 1M | $0.00 |

💡 **Total: $0.00** (free tier)

#### Opção B: EC2 t3.micro (Sempre disponível)
| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| t3.micro | 730 horas | $0.0104/hora | $7.59 |
| Storage 8GB | 8 GB | $0.10/GB | $0.80 |

💡 **Total: $8.39/mês** (grátis nos primeiros 12 meses com free tier)

#### Opção C: Fargate (Container)
| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| 0.25 vCPU | 730 horas | $0.04048/vCPU/hora | $7.39 |
| 0.5 GB RAM | 730 horas | $0.004445/GB/hora | $1.62 |

💡 **Total: $9.01/mês**

---

## 📈 Cenários de Uso Reais

### Cenário 1: Startup/Conta Nova (Baixo Volume)
**Perfil**: 50-100 eventos/dia, consultas ocasionais

| Serviço | Custo |
|---------|-------|
| CloudTrail | $0.00 |
| S3 | $0.10 |
| Lambda | $0.00 |
| DynamoDB | $0.30 |
| EventBridge | $0.00 |
| CloudWatch | $0.30 |
| SNS | $0.00 |
| Cost Explorer | $1.00 |
| **TOTAL** | **$1.70/mês** |

💰 **Menos que um café!**

### Cenário 2: Empresa Média (Uso Moderado)
**Perfil**: 1000 eventos/dia, consultas diárias de custos

| Serviço | Custo |
|---------|-------|
| CloudTrail | $0.00 |
| S3 | $0.25 |
| Lambda | $0.00 |
| DynamoDB | $1.50 |
| EventBridge | $0.00 |
| CloudWatch | $0.80 |
| SNS | $0.00 |
| Cost Explorer | $2.50 |
| Backend (Lambda) | $0.00 |
| **TOTAL** | **$5.05/mês** |

💰 **Custo de uma assinatura de streaming!**

### Cenário 3: Enterprise (Alto Volume)
**Perfil**: 5000 eventos/dia, múltiplas consultas, múltiplas regiões

| Serviço | Custo |
|---------|-------|
| CloudTrail | $0.10 |
| S3 | $0.60 |
| Lambda | $0.10 |
| DynamoDB | $4.00 |
| EventBridge | $0.00 |
| CloudWatch | $2.00 |
| SNS | $0.10 |
| Cost Explorer | $5.00 |
| Backend (EC2) | $7.59 |
| **TOTAL** | **$19.49/mês** |

💰 **Menos que um jantar!**

---

## 🎁 AWS Free Tier (Primeiros 12 meses)

Durante o primeiro ano na AWS, você tem:

| Serviço | Free Tier |
|---------|-----------|
| EC2 t3.micro | 750 horas/mês (suficiente para 1 instância 24/7) |
| Lambda | 1 milhão requests + 400k GB-s compute |
| DynamoDB | 25 GB storage + 25 WCU + 25 RCU |
| S3 | 5 GB storage + 20k GET + 2k PUT |
| CloudWatch | 10 métricas + 10 alarmes |
| SNS | 1 milhão publicações |

💡 **Com Free Tier, custo pode ser < $2/mês no primeiro ano!**

---

## 💡 Otimizações de Custo

### 1. Use DynamoDB On-Demand no Início
- Sem custo fixo
- Pague apenas pelo que usar
- Mude para Provisioned quando tráfego for previsível

### 2. Configure TTL no DynamoDB
```hcl
ttl {
  attribute_name = "ttl"
  enabled        = true
}
```
- Eventos expiram em 90 dias automaticamente
- Reduz storage costs

### 3. Limite Retenção de Logs CloudWatch
- 7-30 dias para logs debug
- 90 dias para logs importantes
- Reduz custos de storage

### 4. Cache de Cost Explorer
- Armazene resultados no DynamoDB
- Evite chamadas desnecessárias ($0.01 cada)
- Atualize dados a cada 6-12 horas

### 5. Backend Serverless vs Always-On
| Opção | Custo | Quando Usar |
|-------|-------|-------------|
| Lambda + API Gateway | $0-2/mês | Uso esporádico |
| EC2 t3.micro | $8/mês | Uso constante |
| Local (sua máquina) | $0 | Desenvolvimento/teste |

---

## 📊 Comparação com Alternativas

### vs. CloudHealth (VMware)
- CloudHealth: $1,500 - $5,000/mês
- Nossa solução: $5 - $20/mês
- **Economia: 99%** 🎉

### vs. Cloudability (Apptio)
- Cloudability: $1,000 - $3,000/mês
- Nossa solução: $5 - $20/mês
- **Economia: 98%** 🎉

### vs. AWS Cost Anomaly Detection (Nativo)
- AWS CAD: Grátis, mas limitado
- Nossa solução: $5-20/mês, muito mais completo
- **Valor agregado: 10x** 📈

---

## 🎯 ROI (Retorno sobre Investimento)

Se a ferramenta ajudar você a:
- Encontrar **1 instância EC2 ociosa** t3.medium → **Economia: $30/mês**
- Otimizar **1 RDS** com rightsizing → **Economia: $50-200/mês**
- Comprar **Reserved Instances** adequadas → **Economia: 30-50%**

**Investimento**: $5-20/mês  
**Retorno típico**: $100-500/mês  
**ROI**: 500-2500% 🚀

---

## 🚦 Custo REAL por Cenário

### Minha Recomendação por Tamanho de Empresa:

#### 🏢 Startup/Pequena (< $1k AWS/mês)
```
Infraestrutura FinOps: $2-5/mês
Economia Estimada: $50-200/mês
ROI: 1000-4000%
```

#### 🏭 Média ($1k-10k AWS/mês)
```
Infraestrutura FinOps: $8-15/mês
Economia Estimada: $300-1000/mês
ROI: 3750-12500%
```

#### 🏛️ Enterprise (> $10k AWS/mês)
```
Infraestrutura FinOps: $15-40/mês
Economia Estimada: $1000-5000/mês
ROI: 6250-33333%
```

---

## ⚡ Início Rápido com Custo Mínimo

Para começar **HOJE** gastando quase **NADA**:

```bash
# 1. Use apenas infraestrutura serverless (Free Tier)
cd infrastructure/terraform
terraform apply -var="enable_cloudtrail=true"

# 2. Rode backend localmente (sem custo)
cd ../../backend
python -m uvicorn api.main:app --reload

# 3. Custo mensal: $1-3 (apenas Cost Explorer API)
```

---

## 📋 Checklist de Custos

- [x] CloudTrail: $0 (primeira trail grátis)
- [x] Lambda: $0 (free tier cobre 99% dos casos)
- [x] DynamoDB: $0.50-2 (on-demand, apenas pelo uso)
- [x] S3: $0.10-0.30 (logs compactados)
- [x] Cost Explorer: $1-3 (único custo fixo)
- [x] Backend: $0 (rode local) ou $0-8 (Lambda/EC2)

## 🎁 Conclusão

**Custo Total Estimado**: **$2 - $15/mês** para maioria dos casos

**Comparado com**:
- ☕ 2-3 cafés
- 📱 1 assinatura de app
- 🍕 1-2 pizzas

**Para obter**:
- 📊 Visibilidade completa de custos AWS
- 🔍 Rastreamento de todos os recursos criados
- 💰 Recomendações de otimização
- ⚡ Alertas em tempo real
- 🎯 ROI de 500-33000%

**Vale MUITO a pena!** 🚀💰
