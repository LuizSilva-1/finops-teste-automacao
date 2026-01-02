"""
Modelos de dados para eventos AWS
"""
from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class EventType(str, Enum):
    """Tipos de eventos AWS"""
    CREATE = "Create"
    MODIFY = "Modify"
    DELETE = "Delete"
    START = "Start"
    STOP = "Stop"


class ResourceType(str, Enum):
    """Tipos de recursos AWS"""
    EC2_INSTANCE = "AWS::EC2::Instance"
    RDS_INSTANCE = "AWS::RDS::DBInstance"
    S3_BUCKET = "AWS::S3::Bucket"
    LAMBDA_FUNCTION = "AWS::Lambda::Function"
    DYNAMODB_TABLE = "AWS::DynamoDB::Table"
    ECS_SERVICE = "AWS::ECS::Service"
    EKS_CLUSTER = "AWS::EKS::Cluster"
    ELASTICACHE_CLUSTER = "AWS::ElastiCache::Cluster"
    VPC = "AWS::EC2::VPC"
    LOAD_BALANCER = "AWS::ElasticLoadBalancingV2::LoadBalancer"
    OTHER = "Other"


class AWSEvent(BaseModel):
    """Modelo de evento AWS"""
    event_id: str = Field(..., description="ID único do evento")
    event_time: datetime = Field(..., description="Timestamp do evento")
    event_type: EventType = Field(..., description="Tipo de evento")
    event_name: str = Field(..., description="Nome da API chamada")
    
    # Informações do recurso
    resource_type: ResourceType = Field(..., description="Tipo do recurso")
    resource_id: Optional[str] = Field(None, description="ID do recurso")
    resource_name: Optional[str] = Field(None, description="Nome do recurso")
    resource_arn: Optional[str] = Field(None, description="ARN do recurso")
    
    # Informações do usuário
    user_identity: Dict[str, Any] = Field(..., description="Identidade do usuário")
    user_name: Optional[str] = Field(None, description="Nome do usuário")
    
    # Informações contextuais
    region: str = Field(..., description="Região AWS")
    source_ip: Optional[str] = Field(None, description="IP de origem")
    
    # Dados adicionais
    request_parameters: Optional[Dict[str, Any]] = Field(None, description="Parâmetros da requisição")
    response_elements: Optional[Dict[str, Any]] = Field(None, description="Elementos da resposta")
    tags: Optional[Dict[str, str]] = Field(default_factory=dict, description="Tags do recurso")
    
    # Custo estimado (se disponível)
    estimated_cost: Optional[float] = Field(None, description="Custo estimado do recurso")
    
    class Config:
        json_schema_extra = {
            "example": {
                "event_id": "abc-123-def",
                "event_time": "2026-01-02T10:30:00Z",
                "event_type": "Create",
                "event_name": "RunInstances",
                "resource_type": "AWS::EC2::Instance",
                "resource_id": "i-1234567890abcdef0",
                "resource_name": "web-server-prod",
                "region": "us-east-1",
                "user_name": "john.doe",
                "tags": {
                    "Environment": "production",
                    "CostCenter": "engineering"
                }
            }
        }


class EventFilter(BaseModel):
    """Filtros para busca de eventos"""
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    event_type: Optional[EventType] = None
    resource_type: Optional[ResourceType] = None
    region: Optional[str] = None
    user_name: Optional[str] = None
    tags: Optional[Dict[str, str]] = None
