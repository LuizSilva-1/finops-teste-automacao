"""
Script para testar integração com AWS
Valida que todas as permissões necessárias estão configuradas
"""
import boto3
import sys
from datetime import datetime, date, timedelta
from botocore.exceptions import ClientError


def print_status(message, status="info"):
    """Imprime mensagem com status"""
    colors = {
        "ok": "\033[92m✓",
        "error": "\033[91m✗",
        "info": "\033[94mℹ",
        "warning": "\033[93m⚠"
    }
    reset = "\033[0m"
    print(f"{colors.get(status, colors['info'])} {message}{reset}")


def test_sts():
    """Testa autenticação AWS"""
    print("\n=== Testando AWS STS ===")
    try:
        sts = boto3.client('sts')
        identity = sts.get_caller_identity()
        print_status(f"Account: {identity['Account']}", "ok")
        print_status(f"User ARN: {identity['Arn']}", "ok")
        return True
    except Exception as e:
        print_status(f"Erro: {str(e)}", "error")
        return False


def test_cost_explorer():
    """Testa acesso ao Cost Explorer"""
    print("\n=== Testando Cost Explorer ===")
    try:
        ce = boto3.client('ce', region_name='us-east-1')
        
        # Testa GetCostAndUsage
        today = date.today()
        yesterday = today - timedelta(days=1)
        
        response = ce.get_cost_and_usage(
            TimePeriod={
                'Start': yesterday.strftime('%Y-%m-%d'),
                'End': today.strftime('%Y-%m-%d')
            },
            Granularity='DAILY',
            Metrics=['UnblendedCost']
        )
        
        print_status("GetCostAndUsage: OK", "ok")
        
        # Testa GetCostForecast
        try:
            end_of_month = date(today.year, today.month + 1 if today.month < 12 else 1, 1)
            response = ce.get_cost_forecast(
                TimePeriod={
                    'Start': today.strftime('%Y-%m-%d'),
                    'End': end_of_month.strftime('%Y-%m-%d')
                },
                Metric='UNBLENDED_COST',
                Granularity='MONTHLY'
            )
            print_status("GetCostForecast: OK", "ok")
        except ClientError as e:
            if 'DataUnavailableException' in str(e):
                print_status("GetCostForecast: Dados insuficientes (OK)", "warning")
            else:
                raise
        
        return True
        
    except Exception as e:
        print_status(f"Erro: {str(e)}", "error")
        return False


def test_cloudtrail():
    """Testa acesso ao CloudTrail"""
    print("\n=== Testando CloudTrail ===")
    try:
        ct = boto3.client('cloudtrail')
        
        # Lista trails
        response = ct.describe_trails()
        trails = response.get('trailList', [])
        print_status(f"Trails encontrados: {len(trails)}", "ok" if trails else "warning")
        
        # Testa LookupEvents
        response = ct.lookup_events(
            MaxResults=1,
            LookupAttributes=[
                {'AttributeKey': 'EventName', 'AttributeValue': 'RunInstances'}
            ]
        )
        print_status("LookupEvents: OK", "ok")
        
        return True
        
    except Exception as e:
        print_status(f"Erro: {str(e)}", "error")
        return False


def test_dynamodb():
    """Testa acesso ao DynamoDB"""
    print("\n=== Testando DynamoDB ===")
    try:
        dynamodb = boto3.client('dynamodb')
        
        # Lista tabelas
        response = dynamodb.list_tables()
        tables = response.get('TableNames', [])
        
        finops_tables = [t for t in tables if t.startswith('finops-')]
        
        if finops_tables:
            print_status(f"Tabelas FinOps encontradas: {len(finops_tables)}", "ok")
            for table in finops_tables:
                print(f"  - {table}")
        else:
            print_status("Nenhuma tabela FinOps encontrada (execute Terraform)", "warning")
        
        return True
        
    except Exception as e:
        print_status(f"Erro: {str(e)}", "error")
        return False


def test_ec2_describe():
    """Testa permissões de describe EC2"""
    print("\n=== Testando EC2 Describe ===")
    try:
        ec2 = boto3.client('ec2')
        
        # Describe instances
        response = ec2.describe_instances(MaxResults=5)
        instance_count = sum(
            len(r['Instances']) 
            for r in response.get('Reservations', [])
        )
        print_status(f"Instâncias encontradas: {instance_count}", "ok")
        
        # Describe regions
        response = ec2.describe_regions()
        regions = response.get('Regions', [])
        print_status(f"Regiões disponíveis: {len(regions)}", "ok")
        
        return True
        
    except Exception as e:
        print_status(f"Erro: {str(e)}", "error")
        return False


def test_lambda():
    """Testa permissões Lambda"""
    print("\n=== Testando Lambda ===")
    try:
        lambda_client = boto3.client('lambda')
        
        # Lista funções
        response = lambda_client.list_functions()
        functions = response.get('Functions', [])
        
        finops_functions = [f for f in functions if 'finops' in f['FunctionName']]
        
        if finops_functions:
            print_status(f"Funções FinOps encontradas: {len(finops_functions)}", "ok")
            for func in finops_functions:
                print(f"  - {func['FunctionName']}")
        else:
            print_status("Nenhuma função FinOps encontrada (execute Terraform)", "warning")
        
        return True
        
    except Exception as e:
        print_status(f"Erro: {str(e)}", "error")
        return False


def main():
    """Executa todos os testes"""
    print("\n" + "="*50)
    print("TESTE DE INTEGRAÇÃO AWS - FinOps")
    print("="*50)
    
    tests = [
        ("STS (Autenticação)", test_sts),
        ("Cost Explorer", test_cost_explorer),
        ("CloudTrail", test_cloudtrail),
        ("DynamoDB", test_dynamodb),
        ("EC2", test_ec2_describe),
        ("Lambda", test_lambda),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print_status(f"Erro inesperado em {test_name}: {str(e)}", "error")
            results.append((test_name, False))
    
    # Sumário
    print("\n" + "="*50)
    print("SUMÁRIO")
    print("="*50)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "ok" if result else "error"
        print_status(f"{test_name}: {'PASSOU' if result else 'FALHOU'}", status)
    
    print(f"\nResultado: {passed}/{total} testes passaram")
    
    if passed == total:
        print_status("\n✨ Todos os testes passaram! Sistema pronto para uso.", "ok")
        return 0
    else:
        print_status(f"\n⚠️  {total - passed} teste(s) falharam. Verifique as permissões.", "error")
        return 1


if __name__ == "__main__":
    sys.exit(main())
