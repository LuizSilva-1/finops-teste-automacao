"""
Configurações da aplicação FinOps
"""
from typing import Optional
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Configurações principais da aplicação"""
    
    # AWS Configuration
    aws_region: str = "us-east-1"
    aws_account_id: str
    aws_profile: str = "default"
    
    # DynamoDB Tables
    dynamodb_events_table: str = "finops-events"
    dynamodb_resources_table: str = "finops-resources"
    dynamodb_costs_table: str = "finops-costs"
    
    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_debug: bool = False
    api_title: str = "FinOps AWS API"
    api_version: str = "1.0.0"
    
    # Security
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Cost Thresholds
    cost_alert_threshold_daily: float = 1000.0
    cost_alert_threshold_monthly: float = 30000.0
    
    # Notifications
    sns_topic_arn: Optional[str] = None
    enable_slack_notifications: bool = False
    slack_webhook_url: Optional[str] = None
    
    # Logging
    log_level: str = "INFO"
    
    # CORS
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    class Config:
        env_file = "../.env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Retorna instância singleton das configurações"""
    return Settings()
