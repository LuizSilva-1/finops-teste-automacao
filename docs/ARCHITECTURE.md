# Arquitetura da Ferramenta FinOps AWS

## Visão Geral

A ferramenta FinOps foi arquitetada para ser escalável, segura e de fácil manutenção, utilizando serviços gerenciados da AWS sempre que possível.

## Componentes

### 1. Event Tracking Layer

**Objetivo**: Capturar e processar todos os eventos de criação/modificação/exclusão de recursos AWS.

```
CloudTrail → EventBridge → Lambda → DynamoDB
                              ↓
                            SNS (Alertas)
```

**Componentes:**
- **CloudTrail**: Captura todas as API calls na conta AWS
- **EventBridge**: Filtra eventos relevantes (EC2, RDS, S3, Lambda, etc.)
- **Lambda Function**: Processa eventos e extrai informações
- **DynamoDB**: Armazena histórico de eventos (TTL 90 dias)
- **SNS**: Notificações para recursos de alto custo

**Fluxo:**
1. Usuário cria recurso AWS (ex: instância EC2)
2. CloudTrail registra evento `RunInstances`
3. EventBridge detecta e dispara Lambda
4. Lambda extrai metadados e salva no DynamoDB
5. Se recurso tem custo significativo, envia notificação SNS

### 2. Cost Analysis Layer

**Objetivo**: Análise detalhada de custos com forecasting e recomendações.

```
Cost Explorer API ← Backend Service → DynamoDB
      ↓                                  ↓
  Budgets API                      Costs Cache
      ↓
Recommendations
```

**Componentes:**
- **AWS Cost Explorer**: Fonte de dados de custos
- **AWS Budgets**: Limites e alertas orçamentários
- **Backend Service**: Processa e agrega dados
- **DynamoDB**: Cache de custos (performance)

**Funcionalidades:**
- Custos diários/mensais
- Breakdown por serviço, região, tag
- Forecasting de gastos
- Recomendações de otimização (RI, rightsizing)
- Alertas de threshold

### 3. API Backend Layer

**Objetivo**: API REST para acesso a dados e funcionalidades.

```
Frontend/CLI → FastAPI → Services → AWS APIs
                  ↓
               JWT Auth
                  ↓
             CORS Enabled
```

**Endpoints Principais:**
- `GET /api/v1/events` - Lista eventos
- `GET /api/v1/costs/daily` - Custos diários
- `GET /api/v1/costs/monthly` - Custos mensais
- `GET /api/v1/costs/optimizations` - Recomendações
- `GET /api/v1/dashboard/overview` - Dashboard completo

**Tecnologias:**
- FastAPI (Python)
- Pydantic (validação)
- Boto3 (AWS SDK)
- Structlog (logging estruturado)

### 4. Data Storage Layer

**DynamoDB Tables:**

**finops-events**
```
Hash Key: event_id
Range Key: event_time
GSI: resource_type + event_time
GSI: user_name + event_time
TTL: 90 dias
```

**finops-resources**
```
Hash Key: resource_id
GSI: resource_type
Sem TTL (histórico permanente)
```

**finops-costs**
```
Hash Key: date
Range Key: service
TTL: 365 dias
```

**Vantagens do DynamoDB:**
- Escalabilidade automática
- Performance consistente
- Backup point-in-time
- Encryption nativa
- Pay-per-request

## Padrões de Arquitetura

### Event-Driven Architecture
Utiliza eventos AWS nativos para captura em tempo real sem polling.

### Serverless-First
Lambdas para processamento, sem gerenciamento de servidores.

### Microservices
Separação clara de responsabilidades:
- Event Tracking
- Cost Analysis
- API Gateway
- Notifications

### Caching Strategy
DynamoDB como cache para Cost Explorer (reduz latência e custos).

## Segurança

### Network Layer
```
Internet → ALB (HTTPS) → API Backend
            ↓ WAF
         (opcional)
```

### IAM Roles
```
Lambda Role:
  - DynamoDB: Read/Write eventos
  - SNS: Publish alertas
  - CloudWatch: Logs

API Role:
  - Cost Explorer: Read
  - Budgets: Read
  - DynamoDB: Read/Write
  - CloudTrail: LookupEvents
  - EC2/RDS/etc: Describe*
```

### Encryption
- Em trânsito: TLS 1.3
- Em repouso: DynamoDB SSE, S3 SSE-S3

### Authentication
- JWT tokens
- IAM roles (para serviços)
- API keys (opcional)

## Escalabilidade

### Horizontal Scaling
- **Lambda**: Escala automaticamente até limites de conta
- **DynamoDB**: Auto-scaling ou on-demand
- **API Backend**: Deploy em ECS/Fargate ou Lambda

### Performance Targets
- Event Processing: < 1s (P99)
- API Response Time: < 500ms (P95)
- Cost Analysis: < 2s (P95)

### Limits
- Lambda concurrent executions: 1000 (default)
- DynamoDB on-demand: Unlimited
- Cost Explorer: 5 requests/second

## Monitoramento

### Métricas
```
CloudWatch Metrics:
  - Lambda: Invocations, Errors, Duration
  - DynamoDB: ConsumedCapacity, ThrottledRequests
  - API: RequestCount, Latency, 4xx/5xx
```

### Logs
```
CloudWatch Logs:
  - Lambda execution logs
  - API access logs
  - Error logs
```

### Alarms
- High error rate (Lambda > 5%)
- High latency (API > 1s)
- Cost anomalies (> threshold)
- DynamoDB throttling

## Disaster Recovery

### Backup Strategy
- **DynamoDB**: Point-in-time recovery (35 dias)
- **CloudTrail**: S3 com versioning
- **Code**: Git repository

### Recovery Objectives
- **RTO**: < 1 hora (Terraform redeploy)
- **RPO**: < 1 minuto (DynamoDB PITR)

## Cost Optimization

### Estimativa de Custos Mensais

**Cenário: 1000 eventos/dia**

| Serviço | Custo Estimado |
|---------|----------------|
| CloudTrail | $2.00 |
| S3 (logs) | $0.50 |
| Lambda (30k invocações) | $0.60 |
| DynamoDB (on-demand) | $5.00 |
| EventBridge | $0.10 |
| SNS | $0.50 |
| Cost Explorer API | $0.01/request (~$3) |
| **Total** | **~$11.70/mês** |

**Nota**: Custos variam com volume. DynamoDB pode ser otimizado com provisioned capacity.

## Deploy

### Infraestrutura como Código
```
Terraform:
  - DynamoDB tables
  - Lambda functions
  - EventBridge rules
  - IAM roles/policies
  - CloudTrail
  - SNS topics
```

### CI/CD Pipeline
```
Git Push → GitHub Actions → Build → Test → Deploy
                                      ↓
                                 Terraform Apply
                                      ↓
                                 Lambda Update
```

## Extensibilidade

### Adicionar Novo Serviço AWS
1. Atualizar EventBridge pattern
2. Adicionar parser em Lambda
3. Adicionar ResourceType enum
4. Testar

### Adicionar Nova Métrica
1. Criar modelo Pydantic
2. Implementar service method
3. Adicionar endpoint FastAPI
4. Documentar

### Integrações Futuras
- Slack/Teams webhooks
- Jira para tickets
- Grafana para visualização
- Data export (CSV/JSON)
- Cost allocation tags automation

## Referencias

- [AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/)
- [AWS FinOps Best Practices](https://aws.amazon.com/blogs/aws-cloud-financial-management/)
- [CloudTrail Event Reference](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference.html)
