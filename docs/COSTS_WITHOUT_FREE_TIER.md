# 💰 Custos SEM AWS Free Tier

## 📊 Resumo Executivo (SEM Free Tier)

| Cenário | Custo Mensal | Quando Usar |
|---------|--------------|------------|
| **Mínimo** | **$15 - $25** | Conta após free tier expirar |
| **Típico** | **$25 - $50** | Empresa média com uso moderado |
| **Alto Volume** | **$50 - $150** | Enterprise, múltiplas regiões |

---

## 📈 Breakdown Detalhado (SEM Free Tier)

### 1. CloudTrail
**Situação**: Conta fora do free tier (já usou 1 trail gratuita)

| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| Management Events | 100,000/mês | $2.00/100k | $2.00 |
| Data Events (S3) | 500,000/mês | $0.10/100k | $0.50 |
| Data Events (Lambda) | 300,000/mês | $0.10/100k | $0.30 |

💡 **Total CloudTrail: $2.80/mês**

### 2. S3 (CloudTrail Logs)
**Situação**: Sem free tier de 5GB

| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| Storage Standard | 10 GB | $0.023/GB | $0.23 |
| PUT Requests | 100,000 | $0.005/1000 | $0.50 |
| GET Requests | 20,000 | $0.0004/1000 | $0.01 |
| Lifecycle transitions | 5 GB | $0.01/1000 | $0.05 |

💡 **Total S3: $0.79/mês**

### 3. Lambda (Event Processor)
**Situação**: Sem free tier de 1M invocações + 400k GB-s

#### Cenário Baixo: 100 eventos/dia
| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| Invocações | 3,000 | $0.0000002/req | $0.60 |
| Compute (256MB, 1s) | 3,000 GB-s | $0.0000167/GB-s | $0.05 |
| Duration | 3,000 | $0.00001667/s | $0.05 |

💡 **Total Lambda (Baixo): $0.70/mês**

#### Cenário Moderado: 1000 eventos/dia
| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| Invocações | 30,000 | $0.0000002/req | $6.00 |
| Compute (256MB, 1s) | 30,000 GB-s | $0.0000167/GB-s | $0.50 |
| Duration | 30,000 | $0.00001667/s | $0.50 |

💡 **Total Lambda (Moderado): $7.00/mês**

#### Cenário Alto: 5000 eventos/dia
| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| Invocações | 150,000 | $0.0000002/req | $30.00 |
| Compute (256MB, 1s) | 150,000 GB-s | $0.0000167/GB-s | $2.50 |
| Duration | 150,000 | $0.00001667/s | $2.50 |

💡 **Total Lambda (Alto): $35.00/mês**

### 4. DynamoDB (On-Demand)
**Situação**: Sem 25 WCU + 25 RCU grátis

#### Cenário Baixo (100 eventos/dia)
| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| Write requests | 3,000 | $1.25/milhão | $3.75 |
| Read requests | 10,000 | $0.25/milhão | $2.50 |
| Storage | 0.5 GB | $0.25/GB | $0.125 |

💡 **Total DynamoDB (Baixo): $6.38/mês**

#### Cenário Moderado (1000 eventos/dia)
| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| Write requests | 30,000 | $1.25/milhão | $37.50 |
| Read requests | 100,000 | $0.25/milhão | $25.00 |
| Storage | 2 GB | $0.25/GB | $0.50 |

💡 **Total DynamoDB (Moderado): $63.00/mês**

#### Cenário Alto (5000 eventos/dia)
| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| Write requests | 150,000 | $1.25/milhão | $187.50 |
| Read requests | 500,000 | $0.25/milhão | $125.00 |
| Storage | 5 GB | $0.25/GB | $1.25 |

💡 **Total DynamoDB (Alto): $313.75/mês**

### 5. EventBridge
**Situação**: Sem free tier de 1M eventos

| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| Custom Events | 100,000 | $1.00/milhão | $0.10 |

💡 **Total EventBridge: $0.10/mês**

### 6. CloudWatch Logs
**Situação**: Sem free tier de 10 métricas

#### Cenário Baixo
| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| Ingestion | 0.5 GB | $0.50/GB | $0.25 |
| Storage | 0.5 GB (30 dias) | $0.03/GB | $0.015 |

💡 **Total CloudWatch (Baixo): $0.27/mês**

#### Cenário Moderado
| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| Ingestion | 5 GB | $0.50/GB | $2.50 |
| Storage | 5 GB (30 dias) | $0.03/GB | $0.15 |

💡 **Total CloudWatch (Moderado): $2.65/mês**

#### Cenário Alto
| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| Ingestion | 20 GB | $0.50/GB | $10.00 |
| Storage | 20 GB (30 dias) | $0.03/GB | $0.60 |

💡 **Total CloudWatch (Alto): $10.60/mês**

### 7. SNS
**Situação**: Sem free tier de 1M publicações

| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| Publicações | 10,000 | $0.50/milhão | $0.005 |
| Email | 100 | Grátis | $0.00 |

💡 **Total SNS: $0.005/mês** (praticamente grátis mesmo sem free tier)

### 8. AWS Cost Explorer API
**Situação**: Sem free tier (sempre pago)

| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| GetCostAndUsage | 100 requests | $0.01/request | $1.00 |
| GetCostForecast | 30 requests | $0.01/request | $0.30 |
| GetRecommendations | 20 requests | $0.01/request | $0.20 |

💡 **Total Cost Explorer: $1.50/mês** (fixo)

### 9. Backend API (Opcional)

#### Opção A: Lambda + API Gateway (Serverless)
| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| API Gateway requests | 100,000 | $0.0035/request | $350.00 |
| Lambda invocations | 100,000 | $0.0000002/req | $20.00 |
| Lambda compute | 50,000 GB-s | $0.0000167/GB-s | $0.83 |

💡 **Total: $370.83/mês** (NÃO recomendado sem Free Tier)

#### Opção B: EC2 t3.micro (SEM Free Tier)
| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| t3.micro On-Demand | 730 horas | $0.0104/hora | $7.59 |
| EBS Storage 8GB | 8 GB | $0.10/GB | $0.80 |
| Data transfer | 5 GB | $0.09/GB | $0.45 |

💡 **Total: $8.84/mês**

#### Opção C: EC2 t3.small (mais confortável)
| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| t3.small On-Demand | 730 horas | $0.0208/hora | $15.18 |
| EBS Storage 20GB | 20 GB | $0.10/GB | $2.00 |
| Data transfer | 10 GB | $0.09/GB | $0.90 |

💡 **Total: $18.08/mês**

#### Opção D: ECS Fargate (Container moderno)
| Item | Quantidade | Custo Unitário | Custo Mensal |
|------|-----------|----------------|--------------|
| 0.25 vCPU | 730 horas | $0.04048/vCPU/hora | $29.55 |
| 0.5 GB RAM | 730 horas | $0.004445/GB/hora | $3.24 |
| CloudWatch | Incluído | - | $0.00 |

💡 **Total: $32.79/mês**

---

## 🎯 Cenários Completos SEM Free Tier

### Cenário 1: Startup/Pequena (Baixo Volume)
**Perfil**: 100 eventos/dia, backend em EC2 t3.micro

| Serviço | Custo |
|---------|-------|
| CloudTrail | $2.80 |
| S3 | $0.79 |
| Lambda | $0.70 |
| DynamoDB | $6.38 |
| EventBridge | $0.10 |
| CloudWatch | $0.27 |
| SNS | $0.01 |
| Cost Explorer | $1.50 |
| EC2 t3.micro | $8.84 |
| **TOTAL** | **$21.39/mês** |

💰 **Menos que um app de assinatura!**

### Cenário 2: Empresa Média (Uso Moderado)
**Perfil**: 1000 eventos/dia, backend em EC2 t3.small

| Serviço | Custo |
|---------|-------|
| CloudTrail | $2.80 |
| S3 | $0.79 |
| Lambda | $7.00 |
| DynamoDB | $63.00 |
| EventBridge | $0.10 |
| CloudWatch | $2.65 |
| SNS | $0.05 |
| Cost Explorer | $1.50 |
| EC2 t3.small | $18.08 |
| **TOTAL** | **$95.97/mês** |

💰 **Preço de 2 refeições no restaurante**

### Cenário 3: Enterprise (Alto Volume)
**Perfil**: 5000 eventos/dia, backend em Fargate

| Serviço | Custo |
|---------|-------|
| CloudTrail | $2.80 |
| S3 | $1.50 |
| Lambda | $35.00 |
| DynamoDB | $313.75 |
| EventBridge | $0.50 |
| CloudWatch | $10.60 |
| SNS | $0.10 |
| Cost Explorer | $1.50 |
| Fargate 0.25 vCPU | $32.79 |
| **TOTAL** | **$398.54/mês** |

💰 **Menos que 1 consultoria de TI/hora**

---

## 🏆 Comparação: Com vs Sem Free Tier

### Startup/Pequena

| | Com Free Tier | Sem Free Tier | Diferença |
|---|---|---|---|
| **Custo Mensal** | $2-5 | $21.39 | +$16.39 |
| **Economia no Ano 1** | $0 | $196.68 | - |
| **Economia após ano 1** | $24-60 | $256.68 | +$197 |

### Empresa Média

| | Com Free Tier | Sem Free Tier | Diferença |
|---|---|---|---|
| **Custo Mensal** | $8-15 | $95.97 | +$80.97 |
| **Economia no Ano 1** | $96-180 | $1,151.64 | +$1,072 |
| **Economia após ano 1** | $96-180 | $1,151.64 | +$972 |

### Enterprise

| | Com Free Tier | Sem Free Tier | Diferença |
|---|---|---|---|
| **Custo Mensal** | $15-40 | $398.54 | +$359 |
| **Economia no Ano 1** | $180-480 | $4,782.48 | +$4,303 |
| **Economia após ano 1** | $180-480 | $4,782.48 | +$4,303 |

---

## 📊 Economia de Custos vs Investimento

Se a ferramenta ajuda você a economizar apenas:

### Cenário 1: Pequena Empresa
- Encontrar 1 instância EC2 ociosa: **-$30/mês**
- Investimento: $21.39/mês
- **ROI: 40% ao mês** ✅

### Cenário 2: Empresa Média
- Rightsizing 1 RDS: **-$100-200/mês**
- Reserved Instances (1 máquina): **-$100-150/mês**
- Investimento: $95.97/mês
- **ROI: 100-300% ao mês** ✅✅✅

### Cenário 3: Enterprise
- Otimizações variadas: **-$500-1000/mês**
- Investimento: $398.54/mês
- **ROI: 125-250% ao mês** ✅✅✅✅

---

## 💡 Dicas para Otimizar Custos

### 1. Usar DynamoDB Provisioned ao invés de On-Demand
**Se uso for previsível:**
```
Provisioned: 10 WCU + 10 RCU = $3.80/mês
On-Demand (moderado): $63.00/mês
Economia: $59.20/mês
```

### 2. Lambda Reserved Concurrency
Se rodar constantemente:
```
On-Demand: ~$35/mês
Reserved (1 concurrency): ~$2/mês (para múltiplos meses)
Economia: ~$33/mês
```

### 3. S3 Intelligent-Tiering
Para arquivos que variam acesso:
```
Standard: $0.79/mês
Intelligent-Tiering: $0.65/mês
Economia: $0.14/mês
```

### 4. CloudWatch Logs Retention
Reduzir de 30 para 7 dias:
```
30 dias: $0.27/mês
7 dias: $0.06/mês
Economia: $0.21/mês
```

### 5. Cost Explorer Cache
Chamar API a cada 6h em vez de contínuo:
```
100 requests/mês: $1.00
30 requests/mês: $0.30
Economia: $0.70/mês
```

---

## 🎯 Melhor Opção: Backend Local + AWS Infra

**Recomendação**: Rodar backend LOCAL (sua máquina) e provisionar apenas:

| Serviço | Custo |
|---------|-------|
| CloudTrail | $2.80 |
| S3 | $0.79 |
| Lambda | $0.70-7.00 |
| DynamoDB | $6.38-63.00 |
| EventBridge | $0.10 |
| CloudWatch | $0.27-2.65 |
| SNS | $0.01-0.05 |
| Cost Explorer | $1.50 |
| **TOTAL (Baixo)** | **$12.55/mês** |
| **TOTAL (Médio)** | **$76.94/mês** |

💰 **Economiza custo do backend (EC2/Fargate) e continua funcional!**

---

## 📋 Checklist de Custos (Sem Free Tier)

- [x] CloudTrail: $2.80 (após grátis esgotar)
- [x] Lambda: $0.70-35 (baseado em volume)
- [x] DynamoDB: $6.38-313.75 (on-demand)
- [x] S3: $0.79-1.50 (logs compactados)
- [x] Cost Explorer: $1.50 (obrigatório)
- [x] Backend: $0 (local) ou $8.84-32.79 (EC2/Fargate)

## 🎁 Conclusão

**Custo Total Estimado (SEM Free Tier)**: **$12 - $400/mês**

| Uso | Custo | Startup | PME | Enterprise |
|-----|-------|---------|-----|------------|
| **Só Infraestrutura AWS** | $12-76 | ✅ | ✅ | ✅ |
| **+ EC2 t3.micro** | $21-85 | ✅ | ✅ | ❌ |
| **+ EC2 t3.small** | $29-94 | ✅ | ✅ | ❌ |
| **+ Fargate** | $45-409 | ❌ | ✅ | ✅ |

**A ferramenta é BARATA mesmo sem Free Tier!** 💰🚀
