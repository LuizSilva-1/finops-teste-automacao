"""
Serviço para rastreamento de eventos AWS via CloudTrail
"""
import boto3
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from boto3.dynamodb.conditions import Key, Attr
import structlog

from models.event import AWSEvent, EventType, ResourceType, EventFilter
from config.settings import get_settings

logger = structlog.get_logger()


class EventTrackerService:
    """Serviço para rastrear eventos AWS"""
    
    def __init__(self):
        # Carrega settings dentro do __init__
        settings = get_settings()
        # Cria session com o profile especificado
        session = boto3.Session(profile_name=settings.aws_profile, region_name=settings.aws_region)
        self.cloudtrail_client = session.client('cloudtrail')
        self.dynamodb = session.resource('dynamodb')
        self.events_table = self.dynamodb.Table(settings.dynamodb_events_table)
        self.settings = settings
        
    def process_cloudtrail_event(self, event: Dict[str, Any]) -> AWSEvent:
        """
        Processa um evento do CloudTrail e converte para nosso modelo
        """
        try:
            # Extrai informações básicas
            event_id = event.get('eventID')
            event_time = datetime.fromisoformat(event.get('eventTime').replace('Z', '+00:00'))
            event_name = event.get('eventName')
            
            # Determina tipo de evento
            event_type = self._determine_event_type(event_name)
            
            # Extrai informações do recurso
            resource_info = self._extract_resource_info(event)
            
            # Extrai informações do usuário
            user_identity = event.get('userIdentity', {})
            user_name = self._extract_user_name(user_identity)
            
            # Cria modelo de evento
            aws_event = AWSEvent(
                event_id=event_id,
                event_time=event_time,
                event_type=event_type,
                event_name=event_name,
                resource_type=resource_info.get('type', ResourceType.OTHER),
                resource_id=resource_info.get('id'),
                resource_name=resource_info.get('name'),
                resource_arn=resource_info.get('arn'),
                user_identity=user_identity,
                user_name=user_name,
                region=event.get('awsRegion'),
                source_ip=event.get('sourceIPAddress'),
                request_parameters=event.get('requestParameters'),
                response_elements=event.get('responseElements'),
                tags=resource_info.get('tags', {})
            )
            
            logger.info(
                "event_processed",
                event_id=event_id,
                event_type=event_type,
                resource_type=resource_info.get('type')
            )
            
            return aws_event
            
        except Exception as e:
            logger.error("error_processing_event", error=str(e), event=event)
            raise
    
    def save_event(self, event: AWSEvent) -> None:
        """
        Salva evento no DynamoDB
        """
        try:
            item = {
                'event_id': event.event_id,
                'event_time': event.event_time.isoformat(),
                'event_type': event.event_type.value,
                'event_name': event.event_name,
                'resource_type': event.resource_type.value,
                'resource_id': event.resource_id,
                'resource_name': event.resource_name,
                'resource_arn': event.resource_arn,
                'user_name': event.user_name,
                'region': event.region,
                'source_ip': event.source_ip,
                'tags': event.tags,
                'estimated_cost': event.estimated_cost,
                # TTL: 90 dias
                'ttl': int((datetime.now() + timedelta(days=90)).timestamp())
            }
            
            self.events_table.put_item(Item=item)
            
            logger.info("event_saved", event_id=event.event_id)
            
        except Exception as e:
            logger.error("error_saving_event", error=str(e), event_id=event.event_id)
            raise
    
    def query_events(
        self,
        filters: EventFilter,
        limit: int = 100
    ) -> List[AWSEvent]:
        """
        Busca eventos com filtros
        """
        try:
            # Constrói expressão de filtro
            filter_expression = None
            
            if filters.start_date:
                filter_expression = Attr('event_time').gte(filters.start_date.isoformat())
            
            if filters.end_date:
                end_filter = Attr('event_time').lte(filters.end_date.isoformat())
                filter_expression = filter_expression & end_filter if filter_expression else end_filter
            
            if filters.event_type:
                type_filter = Attr('event_type').eq(filters.event_type.value)
                filter_expression = filter_expression & type_filter if filter_expression else type_filter
            
            if filters.resource_type:
                resource_filter = Attr('resource_type').eq(filters.resource_type.value)
                filter_expression = filter_expression & resource_filter if filter_expression else resource_filter
            
            # Executa scan com filtros
            scan_kwargs = {'Limit': limit}
            if filter_expression:
                scan_kwargs['FilterExpression'] = filter_expression
            
            response = self.events_table.scan(**scan_kwargs)
            
            # Converte para modelos
            events = []
            for item in response.get('Items', []):
                try:
                    event = AWSEvent(
                        event_id=item['event_id'],
                        event_time=datetime.fromisoformat(item['event_time']),
                        event_type=EventType(item['event_type']),
                        event_name=item['event_name'],
                        resource_type=ResourceType(item['resource_type']),
                        resource_id=item.get('resource_id'),
                        resource_name=item.get('resource_name'),
                        resource_arn=item.get('resource_arn'),
                        user_identity={},
                        user_name=item.get('user_name'),
                        region=item['region'],
                        source_ip=item.get('source_ip'),
                        tags=item.get('tags', {})
                    )
                    events.append(event)
                except Exception as e:
                    logger.warning("error_parsing_event", error=str(e), item=item)
            
            return events
            
        except Exception as e:
            logger.error("error_querying_events", error=str(e))
            raise
    
    def _determine_event_type(self, event_name: str) -> EventType:
        """Determina o tipo de evento baseado no nome"""
        event_name_lower = event_name.lower()
        
        if any(x in event_name_lower for x in ['create', 'run', 'launch', 'allocate']):
            return EventType.CREATE
        elif any(x in event_name_lower for x in ['delete', 'terminate', 'remove']):
            return EventType.DELETE
        elif any(x in event_name_lower for x in ['start', 'resume']):
            return EventType.START
        elif any(x in event_name_lower for x in ['stop', 'pause']):
            return EventType.STOP
        else:
            return EventType.MODIFY
    
    def _extract_resource_info(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """Extrai informações do recurso do evento"""
        resources = event.get('resources', [])
        request_params = event.get('requestParameters', {})
        response_elements = event.get('responseElements', {})
        
        resource_info = {
            'type': ResourceType.OTHER,
            'id': None,
            'name': None,
            'arn': None,
            'tags': {}
        }
        
        # Tenta extrair do campo resources
        if resources:
            resource = resources[0]
            resource_info['arn'] = resource.get('ARN')
            resource_info['type'] = self._map_resource_type(resource.get('type', ''))
        
        # Tenta extrair IDs específicos baseado no serviço
        event_source = event.get('eventSource', '')
        
        if 'ec2' in event_source:
            resource_info['type'] = ResourceType.EC2_INSTANCE
            if 'instancesSet' in response_elements:
                instances = response_elements['instancesSet'].get('items', [])
                if instances:
                    resource_info['id'] = instances[0].get('instanceId')
        
        elif 'rds' in event_source:
            resource_info['type'] = ResourceType.RDS_INSTANCE
            if 'dBInstanceIdentifier' in request_params:
                resource_info['id'] = request_params['dBInstanceIdentifier']
        
        elif 's3' in event_source:
            resource_info['type'] = ResourceType.S3_BUCKET
            if 'bucketName' in request_params:
                resource_info['id'] = request_params['bucketName']
        
        elif 'lambda' in event_source:
            resource_info['type'] = ResourceType.LAMBDA_FUNCTION
            if 'functionName' in request_params:
                resource_info['id'] = request_params['functionName']
        
        # Extrai tags se disponível
        if 'tagSet' in request_params:
            for tag in request_params['tagSet'].get('items', []):
                resource_info['tags'][tag.get('key')] = tag.get('value')
        
        return resource_info
    
    def _extract_user_name(self, user_identity: Dict[str, Any]) -> Optional[str]:
        """Extrai nome do usuário"""
        if 'userName' in user_identity:
            return user_identity['userName']
        elif 'principalId' in user_identity:
            # Para roles assumidas, extrai o nome após a barra
            principal_id = user_identity['principalId']
            if ':' in principal_id:
                return principal_id.split(':')[-1]
        return None
    
    def _map_resource_type(self, cloudtrail_type: str) -> ResourceType:
        """Mapeia tipo do CloudTrail para nosso enum"""
        type_mapping = {
            'AWS::EC2::Instance': ResourceType.EC2_INSTANCE,
            'AWS::RDS::DBInstance': ResourceType.RDS_INSTANCE,
            'AWS::S3::Bucket': ResourceType.S3_BUCKET,
            'AWS::Lambda::Function': ResourceType.LAMBDA_FUNCTION,
            'AWS::DynamoDB::Table': ResourceType.DYNAMODB_TABLE,
        }
        return type_mapping.get(cloudtrail_type, ResourceType.OTHER)
