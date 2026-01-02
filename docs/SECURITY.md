# Guia de Segurança - FinOps AWS

## Princípios de Segurança

### 1. Princípio do Menor Privilégio
Todas as IAM roles e policies seguem o princípio do menor privilégio, concedendo apenas as permissões necessárias.

### 2. Defesa em Profundidade
Múltiplas camadas de segurança:
- Network (VPC, Security Groups)
- Application (IAM, Authentication)
- Data (Encryption)
- Monitoring (CloudTrail, CloudWatch)

## IAM Policies

### Policy da Ferramenta FinOps
A policy `iam-policy.json` concede:

✅ **Leitura (Permitido):**
- Cost Explorer APIs (custos e recomendações)
- CloudTrail (lookup de eventos)
- Descritores de recursos EC2, RDS, Lambda, etc.
- Tags de recursos

✅ **Escrita (Permitido):**
- DynamoDB tables `finops-*` (armazenamento de dados)
- SNS topics `finops-*` (notificações)

❌ **Negado:**
- Criação/modificação/exclusão de recursos AWS
- Acesso a dados sensíveis (S3 objects, RDS data)
- Modificação de IAM policies

### Como Aplicar

```bash
# Criar policy
aws iam create-policy \
  --policy-name FinOpsReadOnlyPolicy \
  --policy-document file://docs/iam-policy.json

# Criar role e anexar policy
aws iam create-role \
  --role-name FinOpsServiceRole \
  --assume-role-policy-document '{
    "Version": "2012-10-17",
    "Statement": [{
      "Effect": "Allow",
      "Principal": {"Service": "lambda.amazonaws.com"},
      "Action": "sts:AssumeRole"
    }]
  }'

aws iam attach-role-policy \
  --role-name FinOpsServiceRole \
  --policy-arn arn:aws:iam::ACCOUNT_ID:policy/FinOpsReadOnlyPolicy
```

## Criptografia

### Em Trânsito
- ✅ TLS 1.3 para todas as comunicações HTTPS
- ✅ HTTPS obrigatório para API endpoints
- ✅ Certificados SSL válidos

### Em Repouso
- ✅ DynamoDB: Server-side encryption habilitada
- ✅ S3 (CloudTrail logs): AES-256 encryption
- ✅ CloudWatch Logs: Encrypted
- ✅ Secrets: AWS Secrets Manager ou Parameter Store

## Autenticação e Autorização

### API Backend
```python
# JWT tokens com expiração
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Senha hash com bcrypt
from passlib.context import CryptContext
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
```

### Recomendações
1. **MFA Obrigatório** para acesso à conta AWS
2. **Rotação de Credenciais** a cada 90 dias
3. **API Keys** com permissões limitadas
4. **IP Whitelisting** quando possível

## CloudTrail

### Configuração Segura
```hcl
enable_log_file_validation = true  # Validação de integridade
is_multi_region_trail = true       # Todas as regiões
include_global_service_events = true
```

### Logs Protegidos
- Armazenados em S3 com versioning
- Bucket policy restritiva (apenas CloudTrail)
- Lifecycle policy (retenção de 90 dias)
- Public access bloqueado

## DynamoDB

### Segurança
```hcl
# Point-in-time recovery
point_in_time_recovery {
  enabled = true
}

# Encryption at rest
server_side_encryption {
  enabled = true
}

# TTL para limpeza automática
ttl {
  attribute_name = "ttl"
  enabled = true
}
```

## Lambda Functions

### Boas Práticas
1. **Timeout Limitado**: 60 segundos
2. **Memória Controlada**: 256 MB
3. **Environment Variables**: Não armazenar secrets
4. **VPC** (opcional): Para acesso a recursos privados
5. **Logs**: CloudWatch Logs com retenção limitada

### Secrets Management
```python
import boto3

# Usar Secrets Manager
client = boto3.client('secretsmanager')
secret = client.get_secret_value(SecretId='finops/api-key')
```

## Network Security

### API Backend
- Deploy em VPC privada (recomendado)
- ALB com WAF (para produção)
- Security Groups restritivos
- HTTPS obrigatório

### Exemplo Security Group
```hcl
resource "aws_security_group" "api" {
  name = "finops-api"
  
  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["10.0.0.0/8"]  # Rede interna apenas
  }
}
```

## Monitoring e Auditoria

### CloudWatch Alarms
- Custos anormais
- Tentativas de acesso negadas
- Erros de Lambda
- Alta latência de API

### CloudTrail Insights
```bash
aws cloudtrail put-insight-selectors \
  --trail-name finops-trail \
  --insight-selectors '[{"InsightType": "ApiCallRateInsight"}]'
```

### Logs para Análise
- CloudTrail: Todas as API calls
- CloudWatch Logs: Logs de aplicação
- VPC Flow Logs: Tráfego de rede (se aplicável)

## Compliance

### AWS Well-Architected Framework
✅ Security Pillar implementado:
- IAM roles com least privilege
- Encryption em trânsito e repouso
- Logging e monitoring
- Automated security responses

### Checklist de Segurança

- [ ] MFA habilitado para usuários admin
- [ ] CloudTrail habilitado em todas as regiões
- [ ] Logs criptografados
- [ ] Secrets não hard-coded
- [ ] IAM policies revisadas
- [ ] Security Groups restritivos
- [ ] Backups habilitados (DynamoDB PITR)
- [ ] Alertas configurados
- [ ] Rotação de credenciais agendada
- [ ] Política de retenção de logs definida

## Incident Response

### Em Caso de Comprometimento

1. **Isolar**: Revogar credenciais comprometidas
2. **Analisar**: Revisar CloudTrail logs
3. **Remediar**: Rotacionar todas as credenciais
4. **Documentar**: Lições aprendidas

### Contatos de Emergência
- AWS Support: https://console.aws.amazon.com/support/
- AWS Security: aws-security@amazon.com

## Atualizações

### Manter Segurança Atualizada
```bash
# Atualizar dependências Python
pip list --outdated
pip install --upgrade package-name

# Scan de vulnerabilidades
pip install safety
safety check

# Terraform
terraform plan  # Revisar mudanças antes de aplicar
```

## Recursos Adicionais

- [AWS Security Best Practices](https://aws.amazon.com/security/best-practices/)
- [AWS Well-Architected Security Pillar](https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
