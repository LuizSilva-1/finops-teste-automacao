"""
Lambda function para processar eventos do CloudTrail via EventBridge
"""
import json
import boto3
import os
from datetime import datetime
from typing import Dict, Any

# Variáveis de ambiente
DYNAMODB_TABLE = os.environ.get('DYNAMODB_EVENTS_TABLE', 'finops-events')
SNS_TOPIC_ARN = os.environ.get('SNS_TOPIC_ARN')

# Clientes AWS
dynamodb = boto3.resource('dynamodb')
sns_client = boto3.client('sns')
table = dynamodb.Table(DYNAMODB_TABLE)


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Handler principal da Lambda
    
    Recebe eventos do EventBridge conectado ao CloudTrail
    e processa para armazenamento e análise
    """
    print(f"Recebido evento: {json.dumps(event)}")
    
    try:
        # Extrai detalhes do evento CloudTrail
        detail = event.get('detail', {})
        
        # Informações básicas
        event_id = detail.get('eventID')
        event_time = detail.get('eventTime')
        event_name = detail.get('eventName')
        event_source = detail.get('eventSource', '')
        
        # Informações do usuário
        user_identity = detail.get('userIdentity', {})
        user_name = extract_user_name(user_identity)
        
        # Informações do recurso
        resource_info = extract_resource_info(detail)
        
        # Determina tipo de evento
        event_type = determine_event_type(event_name)
        
        # Prepara item para DynamoDB
        item = {
            'event_id': event_id,
            'event_time': event_time,
            'event_type': event_type,
            'event_name': event_name,
            'event_source': event_source,
            'resource_type': resource_info['type'],
            'resource_id': resource_info.get('id'),
            'resource_name': resource_info.get('name'),
            'user_name': user_name,
            'region': detail.get('awsRegion'),
            'source_ip': detail.get('sourceIPAddress'),
            'user_agent': detail.get('userAgent'),
            'tags': resource_info.get('tags', {}),
            'request_params': json.dumps(detail.get('requestParameters', {})),
            'ttl': int((datetime.now().timestamp() + 7776000))  # 90 dias
        }
        
        # Salva no DynamoDB
        table.put_item(Item=item)
        
        print(f"Evento salvo: {event_id} - {event_type} - {resource_info['type']}")
        
        # Se é criação de recurso com custo significativo, envia notificação
        if should_notify(event_type, resource_info['type']):
            send_notification(item)
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'Evento processado com sucesso',
                'event_id': event_id
            })
        }
        
    except Exception as e:
        print(f"Erro processando evento: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({
                'message': 'Erro processando evento',
                'error': str(e)
            })
        }


def determine_event_type(event_name: str) -> str:
    """Determina o tipo de evento baseado no nome"""
    event_name_lower = event_name.lower()
    
    if any(x in event_name_lower for x in ['create', 'run', 'launch', 'allocate', 'start']):
        return 'Create'
    elif any(x in event_name_lower for x in ['delete', 'terminate', 'remove']):
        return 'Delete'
    elif 'stop' in event_name_lower:
        return 'Stop'
    else:
        return 'Modify'


def extract_resource_info(detail: Dict[str, Any]) -> Dict[str, Any]:
    """Extrai informações do recurso"""
    resources = detail.get('resources', [])
    request_params = detail.get('requestParameters', {})
    response_elements = detail.get('responseElements', {})
    event_source = detail.get('eventSource', '')
    
    resource_info = {
        'type': 'Other',
        'id': None,
        'name': None,
        'tags': {}
    }
    
    # Mapeia por serviço
    if 'ec2' in event_source:
        resource_info['type'] = 'EC2'
        if 'instancesSet' in response_elements:
            instances = response_elements['instancesSet'].get('items', [])
            if instances:
                resource_info['id'] = instances[0].get('instanceId')
        elif 'instanceId' in request_params:
            resource_info['id'] = request_params['instanceId']
            
    elif 'rds' in event_source:
        resource_info['type'] = 'RDS'
        if 'dBInstanceIdentifier' in request_params:
            resource_info['id'] = request_params['dBInstanceIdentifier']
            resource_info['name'] = request_params['dBInstanceIdentifier']
            
    elif 's3' in event_source:
        resource_info['type'] = 'S3'
        if 'bucketName' in request_params:
            resource_info['id'] = request_params['bucketName']
            resource_info['name'] = request_params['bucketName']
            
    elif 'lambda' in event_source:
        resource_info['type'] = 'Lambda'
        if 'functionName' in request_params:
            resource_info['id'] = request_params['functionName']
            resource_info['name'] = request_params['functionName']
            
    elif 'dynamodb' in event_source:
        resource_info['type'] = 'DynamoDB'
        if 'tableName' in request_params:
            resource_info['id'] = request_params['tableName']
            resource_info['name'] = request_params['tableName']
    
    # Extrai tags
    if 'tagSet' in request_params:
        for tag in request_params['tagSet'].get('items', []):
            resource_info['tags'][tag.get('key')] = tag.get('value')
    
    return resource_info


def extract_user_name(user_identity: Dict[str, Any]) -> str:
    """Extrai nome do usuário"""
    if 'userName' in user_identity:
        return user_identity['userName']
    elif 'principalId' in user_identity:
        principal_id = user_identity['principalId']
        if ':' in principal_id:
            return principal_id.split(':')[-1]
    return 'Unknown'


def should_notify(event_type: str, resource_type: str) -> bool:
    """Determina se deve enviar notificação"""
    # Notifica criações de recursos com custo significativo
    high_cost_resources = ['EC2', 'RDS', 'ElastiCache', 'EKS']
    return event_type == 'Create' and resource_type in high_cost_resources


def send_notification(item: Dict[str, Any]) -> None:
    """Envia notificação via SNS"""
    if not SNS_TOPIC_ARN:
        return
    
    try:
        message = f"""
        🚨 Novo Recurso Criado - FinOps Alert
        
        Tipo: {item['resource_type']}
        ID: {item.get('resource_id', 'N/A')}
        Nome: {item.get('resource_name', 'N/A')}
        Região: {item['region']}
        Usuário: {item['user_name']}
        Timestamp: {item['event_time']}
        
        Por favor, verifique se este recurso está devidamente taggeado e autorizado.
        """
        
        sns_client.publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject='FinOps: Novo Recurso Criado',
            Message=message
        )
        
        print(f"Notificação enviada para {SNS_TOPIC_ARN}")
        
    except Exception as e:
        print(f"Erro enviando notificação: {str(e)}")
