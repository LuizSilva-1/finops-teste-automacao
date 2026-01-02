"""
Serviço para análise de custos AWS
"""
import boto3
from datetime import datetime, timedelta, date
from typing import List, Optional, Dict
from decimal import Decimal
import structlog

from models.cost import (
    CostBreakdown, DailyCost, MonthlyCost, CostAlert,
    CostOptimization, BudgetStatus
)
from config.settings import get_settings

logger = structlog.get_logger()


class CostAnalyzerService:
    """Serviço para análise de custos AWS"""
    
    def __init__(self):
        # Carrega settings dentro do __init__
        settings = get_settings()
        # Cria session com o profile especificado
        session = boto3.Session(profile_name=settings.aws_profile, region_name='us-east-1')
        self.ce_client = session.client('ce')  # Cost Explorer é global
        self.budgets_client = session.client('budgets')
        
        session_dynamo = boto3.Session(profile_name=settings.aws_profile, region_name=settings.aws_region)
        self.dynamodb = session_dynamo.resource('dynamodb')
        self.costs_table = self.dynamodb.Table(settings.dynamodb_costs_table)
        self.settings = settings
    
    def get_daily_costs(
        self,
        start_date: date,
        end_date: date
    ) -> List[DailyCost]:
        """
        Obtém custos diários do AWS Cost Explorer
        """
        try:
            response = self.ce_client.get_cost_and_usage(
                TimePeriod={
                    'Start': start_date.strftime('%Y-%m-%d'),
                    'End': end_date.strftime('%Y-%m-%d')
                },
                Granularity='DAILY',
                Metrics=['UnblendedCost'],
                GroupBy=[
                    {'Type': 'DIMENSION', 'Key': 'SERVICE'}
                ]
            )
            
            daily_costs = []
            
            for result in response['ResultsByTime']:
                cost_date = datetime.strptime(result['TimePeriod']['Start'], '%Y-%m-%d').date()
                
                # Processa breakdown por serviço
                breakdown = []
                total = 0.0
                
                for group in result['Groups']:
                    service = group['Keys'][0]
                    amount = float(group['Metrics']['UnblendedCost']['Amount'])
                    
                    if amount > 0:
                        breakdown.append(CostBreakdown(
                            service=service,
                            amount=amount,
                            unit=group['Metrics']['UnblendedCost']['Unit']
                        ))
                        total += amount
                
                daily_costs.append(DailyCost(
                    date=cost_date,
                    total_cost=total,
                    breakdown=breakdown
                ))
            
            logger.info(
                "daily_costs_retrieved",
                start_date=start_date,
                end_date=end_date,
                days=len(daily_costs)
            )
            
            return daily_costs
            
        except Exception as e:
            logger.error("error_getting_daily_costs", error=str(e))
            raise
    
    def get_monthly_cost(self, year: int, month: int) -> MonthlyCost:
        """
        Obtém custo mensal completo com breakdown e forecast
        """
        try:
            # Define período
            start_date = date(year, month, 1)
            if month == 12:
                end_date = date(year + 1, 1, 1)
            else:
                end_date = date(year, month + 1, 1)
            
            # Obtém custos diários
            daily_costs = self.get_daily_costs(start_date, end_date)
            
            # Calcula total
            total_cost = sum(dc.total_cost for dc in daily_costs)
            
            # Agrega breakdown por serviço
            service_costs: Dict[str, float] = {}
            for dc in daily_costs:
                for breakdown in dc.breakdown:
                    service_costs[breakdown.service] = service_costs.get(
                        breakdown.service, 0
                    ) + breakdown.amount
            
            breakdown = [
                CostBreakdown(service=service, amount=amount, unit="USD")
                for service, amount in sorted(
                    service_costs.items(),
                    key=lambda x: x[1],
                    reverse=True
                )
            ]
            
            # Obtém forecast
            forecast = self._get_cost_forecast(start_date, end_date)
            
            monthly_cost = MonthlyCost(
                year=year,
                month=month,
                total_cost=total_cost,
                daily_costs=daily_costs,
                breakdown=breakdown,
                forecast=forecast
            )
            
            logger.info(
                "monthly_cost_calculated",
                year=year,
                month=month,
                total=total_cost,
                forecast=forecast
            )
            
            return monthly_cost
            
        except Exception as e:
            logger.error("error_getting_monthly_cost", error=str(e))
            raise
    
    def get_cost_by_tags(
        self,
        start_date: date,
        end_date: date,
        tag_key: str
    ) -> Dict[str, float]:
        """
        Obtém custos agrupados por tag
        """
        try:
            response = self.ce_client.get_cost_and_usage(
                TimePeriod={
                    'Start': start_date.strftime('%Y-%m-%d'),
                    'End': end_date.strftime('%Y-%m-%d')
                },
                Granularity='MONTHLY',
                Metrics=['UnblendedCost'],
                GroupBy=[
                    {'Type': 'TAG', 'Key': tag_key}
                ]
            )
            
            costs_by_tag = {}
            
            for result in response['ResultsByTime']:
                for group in result['Groups']:
                    tag_value = group['Keys'][0]
                    if tag_value.startswith(f'{tag_key}$'):
                        tag_value = tag_value.split('$')[1]
                    
                    amount = float(group['Metrics']['UnblendedCost']['Amount'])
                    costs_by_tag[tag_value] = costs_by_tag.get(tag_value, 0) + amount
            
            return costs_by_tag
            
        except Exception as e:
            logger.error("error_getting_cost_by_tags", error=str(e), tag_key=tag_key)
            raise
    
    def check_cost_alerts(self) -> List[CostAlert]:
        """
        Verifica alertas de custo baseado em thresholds
        """
        alerts = []
        
        try:
            # Verifica custo diário
            today = date.today()
            yesterday = today - timedelta(days=1)
            
            daily_costs = self.get_daily_costs(yesterday, today)
            if daily_costs:
                yesterday_cost = daily_costs[0].total_cost
                
                if yesterday_cost > self.settings.cost_alert_threshold_daily:
                    alert = CostAlert(
                        alert_id=f"daily-{yesterday.isoformat()}",
                        timestamp=datetime.now(),
                        alert_type="daily_threshold",
                        threshold=self.settings.cost_alert_threshold_daily,
                        current_value=yesterday_cost,
                        percentage=(yesterday_cost / self.settings.cost_alert_threshold_daily) * 100,
                        message=f"Custo diário de ${yesterday_cost:.2f} excedeu limite de ${self.settings.cost_alert_threshold_daily:.2f}",
                        severity="warning" if yesterday_cost < self.settings.cost_alert_threshold_daily * 1.5 else "critical"
                    )
                    alerts.append(alert)
            
            # Verifica custo mensal
            monthly_cost = self.get_monthly_cost(today.year, today.month)
            
            if monthly_cost.forecast and monthly_cost.forecast > self.settings.cost_alert_threshold_monthly:
                alert = CostAlert(
                    alert_id=f"monthly-{today.year}-{today.month}",
                    timestamp=datetime.now(),
                    alert_type="monthly_forecast",
                    threshold=self.settings.cost_alert_threshold_monthly,
                    current_value=monthly_cost.forecast,
                    percentage=(monthly_cost.forecast / self.settings.cost_alert_threshold_monthly) * 100,
                    message=f"Previsão mensal de ${monthly_cost.forecast:.2f} excederá limite de ${self.settings.cost_alert_threshold_monthly:.2f}",
                    severity="warning"
                )
                alerts.append(alert)
            
            return alerts
            
        except Exception as e:
            logger.error("error_checking_alerts", error=str(e))
            return alerts
    
    def get_optimization_recommendations(self) -> List[CostOptimization]:
        """
        Obtém recomendações de otimização de custos
        """
        recommendations = []
        
        try:
            # Recomendações de Reserved Instances
            ri_recommendations = self._get_ri_recommendations()
            recommendations.extend(ri_recommendations)
            
            # Recomendações de rightsizing
            rightsizing_recommendations = self._get_rightsizing_recommendations()
            recommendations.extend(rightsizing_recommendations)
            
            logger.info(
                "optimization_recommendations_retrieved",
                count=len(recommendations)
            )
            
            return recommendations
            
        except Exception as e:
            logger.error("error_getting_recommendations", error=str(e))
            return recommendations
    
    def _get_cost_forecast(self, start_date: date, end_date: date) -> Optional[float]:
        """Obtém previsão de custo"""
        try:
            response = self.ce_client.get_cost_forecast(
                TimePeriod={
                    'Start': start_date.strftime('%Y-%m-%d'),
                    'End': end_date.strftime('%Y-%m-%d')
                },
                Metric='UNBLENDED_COST',
                Granularity='MONTHLY'
            )
            
            return float(response['Total']['Amount'])
            
        except Exception as e:
            logger.warning("error_getting_forecast", error=str(e))
            return None
    
    def _get_ri_recommendations(self) -> List[CostOptimization]:
        """Obtém recomendações de Reserved Instances"""
        recommendations = []
        
        try:
            response = self.ce_client.get_reservation_purchase_recommendation(
                Service='Amazon Elastic Compute Cloud - Compute',
                LookbackPeriodInDays='THIRTY_DAYS',
                TermInYears='ONE_YEAR',
                PaymentOption='NO_UPFRONT'
            )
            
            for rec in response.get('Recommendations', []):
                details = rec.get('RecommendationDetail', {})
                
                recommendation = CostOptimization(
                    recommendation_id=f"ri-{rec.get('AccountId', 'unknown')}",
                    resource_type="EC2",
                    resource_id=rec.get('AccountId', 'unknown'),
                    current_cost=float(details.get('EstimatedMonthlyOnDemandCost', {}).get('Amount', 0)),
                    estimated_savings=float(details.get('EstimatedMonthlySavingsAmount', {}).get('Amount', 0)),
                    recommendation_type="reserved",
                    description=f"Comprar Reserved Instances para otimizar custos",
                    action_required="Revisar e comprar RIs recomendadas",
                    priority="medium"
                )
                recommendations.append(recommendation)
                
        except Exception as e:
            logger.warning("error_getting_ri_recommendations", error=str(e))
        
        return recommendations
    
    def _get_rightsizing_recommendations(self) -> List[CostOptimization]:
        """Obtém recomendações de rightsizing"""
        recommendations = []
        
        try:
            response = self.ce_client.get_rightsizing_recommendation(
                Service='AmazonEC2'
            )
            
            for rec in response.get('RightsizingRecommendations', []):
                current = rec.get('CurrentInstance', {})
                details = rec.get('ModifyRecommendationDetail', {})
                
                recommendation = CostOptimization(
                    recommendation_id=rec.get('InstanceId', 'unknown'),
                    resource_type="EC2",
                    resource_id=rec.get('InstanceId', 'unknown'),
                    current_cost=float(current.get('MonthlyCost', 0)),
                    estimated_savings=float(details.get('TargetInstances', [{}])[0].get('EstimatedMonthlySavings', 0)),
                    recommendation_type="rightsizing",
                    description=f"Redimensionar instância para otimizar custos",
                    action_required=f"Alterar tipo de instância",
                    priority="high"
                )
                recommendations.append(recommendation)
                
        except Exception as e:
            logger.warning("error_getting_rightsizing_recommendations", error=str(e))
        
        return recommendations
