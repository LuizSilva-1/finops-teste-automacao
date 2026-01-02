"""
Modelos de dados para custos AWS
"""
from datetime import date, datetime
from typing import Optional, Dict, List
from pydantic import BaseModel, Field
from decimal import Decimal


class CostBreakdown(BaseModel):
    """Breakdown detalhado de custos"""
    service: str = Field(..., description="Nome do serviço AWS")
    amount: float = Field(..., description="Valor gasto")
    unit: str = Field(default="USD", description="Moeda")
    usage_quantity: Optional[float] = Field(None, description="Quantidade usada")
    usage_unit: Optional[str] = Field(None, description="Unidade de uso")


class DailyCost(BaseModel):
    """Custo diário"""
    cost_date: date = Field(..., description="Data", alias="date")
    total_cost: float = Field(..., description="Custo total do dia")
    breakdown: List[CostBreakdown] = Field(default_factory=list, description="Breakdown por serviço")
    tags: Optional[Dict[str, float]] = Field(None, description="Custos por tag")


class MonthlyCost(BaseModel):
    """Custo mensal"""
    year: int = Field(..., description="Ano")
    month: int = Field(..., ge=1, le=12, description="Mês")
    total_cost: float = Field(..., description="Custo total do mês")
    daily_costs: List[DailyCost] = Field(default_factory=list, description="Custos diários")
    breakdown: List[CostBreakdown] = Field(default_factory=list, description="Breakdown por serviço")
    forecast: Optional[float] = Field(None, description="Previsão de custo fim do mês")


class CostAlert(BaseModel):
    """Alerta de custo"""
    alert_id: str = Field(..., description="ID do alerta")
    timestamp: datetime = Field(..., description="Timestamp do alerta")
    alert_type: str = Field(..., description="Tipo de alerta")
    threshold: float = Field(..., description="Limite configurado")
    current_value: float = Field(..., description="Valor atual")
    percentage: float = Field(..., description="Percentual do limite")
    message: str = Field(..., description="Mensagem do alerta")
    severity: str = Field(..., description="Severidade: info, warning, critical")


class CostOptimization(BaseModel):
    """Recomendação de otimização de custo"""
    recommendation_id: str = Field(..., description="ID da recomendação")
    resource_type: str = Field(..., description="Tipo de recurso")
    resource_id: str = Field(..., description="ID do recurso")
    current_cost: float = Field(..., description="Custo atual mensal")
    estimated_savings: float = Field(..., description="Economia estimada mensal")
    recommendation_type: str = Field(..., description="Tipo: rightsizing, reserved, unused")
    description: str = Field(..., description="Descrição da recomendação")
    action_required: str = Field(..., description="Ação necessária")
    priority: str = Field(..., description="Prioridade: low, medium, high")


class BudgetStatus(BaseModel):
    """Status do orçamento"""
    budget_name: str = Field(..., description="Nome do orçamento")
    budget_limit: float = Field(..., description="Limite do orçamento")
    current_spend: float = Field(..., description="Gasto atual")
    forecasted_spend: Optional[float] = Field(None, description="Gasto previsto")
    percentage_used: float = Field(..., description="Percentual usado")
    period_start: date = Field(..., description="Início do período")
    period_end: date = Field(..., description="Fim do período")
    is_exceeded: bool = Field(..., description="Se excedeu o orçamento")
