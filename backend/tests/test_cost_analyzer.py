import pytest
from datetime import date, timedelta
from unittest.mock import Mock, patch
from backend.services.cost_analyzer import CostAnalyzerService
from backend.models.cost import CostBreakdown, DailyCost


@pytest.fixture
def cost_analyzer():
    """Fixture para CostAnalyzerService"""
    return CostAnalyzerService()


@pytest.fixture
def mock_cost_explorer_response():
    """Mock de resposta do Cost Explorer"""
    return {
        'ResultsByTime': [
            {
                'TimePeriod': {
                    'Start': '2026-01-01',
                    'End': '2026-01-02'
                },
                'Groups': [
                    {
                        'Keys': ['Amazon Elastic Compute Cloud - Compute'],
                        'Metrics': {
                            'UnblendedCost': {
                                'Amount': '125.50',
                                'Unit': 'USD'
                            }
                        }
                    },
                    {
                        'Keys': ['Amazon Relational Database Service'],
                        'Metrics': {
                            'UnblendedCost': {
                                'Amount': '75.25',
                                'Unit': 'USD'
                            }
                        }
                    }
                ]
            }
        ]
    }


@patch('boto3.client')
def test_get_daily_costs(mock_boto_client, cost_analyzer, mock_cost_explorer_response):
    """Testa obtenção de custos diários"""
    # Mock do cliente Cost Explorer
    mock_ce = Mock()
    mock_ce.get_cost_and_usage.return_value = mock_cost_explorer_response
    mock_boto_client.return_value = mock_ce
    
    # Recria analyzer com mock
    cost_analyzer.ce_client = mock_ce
    
    start = date(2026, 1, 1)
    end = date(2026, 1, 2)
    
    daily_costs = cost_analyzer.get_daily_costs(start, end)
    
    assert len(daily_costs) == 1
    assert isinstance(daily_costs[0], DailyCost)
    assert daily_costs[0].date == start
    assert daily_costs[0].total_cost == 200.75  # 125.50 + 75.25
    assert len(daily_costs[0].breakdown) == 2


@patch('boto3.client')
def test_get_monthly_cost(mock_boto_client, cost_analyzer, mock_cost_explorer_response):
    """Testa obtenção de custo mensal"""
    mock_ce = Mock()
    mock_ce.get_cost_and_usage.return_value = mock_cost_explorer_response
    mock_ce.get_cost_forecast.return_value = {
        'Total': {'Amount': '6500.00'}
    }
    mock_boto_client.return_value = mock_ce
    
    cost_analyzer.ce_client = mock_ce
    
    monthly_cost = cost_analyzer.get_monthly_cost(2026, 1)
    
    assert monthly_cost.year == 2026
    assert monthly_cost.month == 1
    assert monthly_cost.total_cost > 0
    assert monthly_cost.forecast == 6500.00


def test_cost_breakdown_model():
    """Testa modelo de breakdown de custo"""
    breakdown = CostBreakdown(
        service='Amazon EC2',
        amount=100.50,
        unit='USD'
    )
    
    assert breakdown.service == 'Amazon EC2'
    assert breakdown.amount == 100.50
    assert breakdown.unit == 'USD'


def test_daily_cost_model():
    """Testa modelo de custo diário"""
    breakdown = CostBreakdown(service='EC2', amount=100.0, unit='USD')
    
    daily = DailyCost(
        date=date(2026, 1, 1),
        total_cost=100.0,
        breakdown=[breakdown]
    )
    
    assert daily.date == date(2026, 1, 1)
    assert daily.total_cost == 100.0
    assert len(daily.breakdown) == 1


@patch('boto3.client')
def test_check_cost_alerts_threshold_exceeded(mock_boto_client, cost_analyzer):
    """Testa alertas quando threshold é excedido"""
    # Mock de custos altos
    mock_ce = Mock()
    mock_ce.get_cost_and_usage.return_value = {
        'ResultsByTime': [
            {
                'TimePeriod': {'Start': '2026-01-01', 'End': '2026-01-02'},
                'Groups': [
                    {
                        'Keys': ['EC2'],
                        'Metrics': {'UnblendedCost': {'Amount': '2000.00', 'Unit': 'USD'}}
                    }
                ]
            }
        ]
    }
    mock_ce.get_cost_forecast.return_value = {'Total': {'Amount': '50000.00'}}
    
    cost_analyzer.ce_client = mock_ce
    
    alerts = cost_analyzer.check_cost_alerts()
    
    # Deve gerar alertas pois excede thresholds
    assert len(alerts) > 0


@patch('boto3.client')
def test_get_cost_by_tags(mock_boto_client, cost_analyzer):
    """Testa obtenção de custos por tags"""
    mock_ce = Mock()
    mock_ce.get_cost_and_usage.return_value = {
        'ResultsByTime': [
            {
                'TimePeriod': {'Start': '2026-01-01', 'End': '2026-02-01'},
                'Groups': [
                    {
                        'Keys': ['Environment$production'],
                        'Metrics': {'UnblendedCost': {'Amount': '1500.00', 'Unit': 'USD'}}
                    },
                    {
                        'Keys': ['Environment$development'],
                        'Metrics': {'UnblendedCost': {'Amount': '500.00', 'Unit': 'USD'}}
                    }
                ]
            }
        ]
    }
    
    cost_analyzer.ce_client = mock_ce
    
    costs = cost_analyzer.get_cost_by_tags(
        date(2026, 1, 1),
        date(2026, 2, 1),
        'Environment'
    )
    
    assert costs['production'] == 1500.00
    assert costs['development'] == 500.00
