import pytest
from fastapi.testclient import TestClient
from datetime import date, datetime, timedelta
from unittest.mock import Mock, patch

from backend.api.main import app
from backend.models.event import AWSEvent, EventType, ResourceType


@pytest.fixture
def client():
    """Fixture para TestClient"""
    return TestClient(app)


def test_health_check(client):
    """Testa endpoint de health check"""
    response = client.get("/health")
    
    assert response.status_code == 200
    data = response.json()
    assert data['status'] == 'healthy'
    assert 'timestamp' in data
    assert 'version' in data


@patch('backend.services.event_tracker.EventTrackerService.query_events')
def test_get_events(mock_query_events, client):
    """Testa endpoint de listagem de eventos"""
    # Mock de eventos
    mock_events = [
        AWSEvent(
            event_id='test-1',
            event_time=datetime.now(),
            event_type=EventType.CREATE,
            event_name='RunInstances',
            resource_type=ResourceType.EC2_INSTANCE,
            user_identity={},
            region='us-east-1'
        )
    ]
    mock_query_events.return_value = mock_events
    
    response = client.get("/api/v1/events?limit=10")
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]['event_id'] == 'test-1'


@patch('backend.services.event_tracker.EventTrackerService.query_events')
def test_get_event_statistics(mock_query_events, client):
    """Testa endpoint de estatísticas"""
    mock_events = [
        AWSEvent(
            event_id='test-1',
            event_time=datetime.now(),
            event_type=EventType.CREATE,
            event_name='RunInstances',
            resource_type=ResourceType.EC2_INSTANCE,
            user_identity={},
            user_name='john.doe',
            region='us-east-1'
        ),
        AWSEvent(
            event_id='test-2',
            event_time=datetime.now(),
            event_type=EventType.DELETE,
            event_name='TerminateInstances',
            resource_type=ResourceType.EC2_INSTANCE,
            user_identity={},
            user_name='john.doe',
            region='us-east-1'
        )
    ]
    mock_query_events.return_value = mock_events
    
    response = client.get("/api/v1/events/statistics")
    
    assert response.status_code == 200
    data = response.json()
    assert data['total'] == 2
    assert 'by_type' in data
    assert 'by_resource' in data
    assert 'by_region' in data


@patch('backend.services.cost_analyzer.CostAnalyzerService.get_daily_costs')
def test_get_daily_costs(mock_get_daily_costs, client):
    """Testa endpoint de custos diários"""
    from backend.models.cost import DailyCost, CostBreakdown
    
    mock_daily_costs = [
        DailyCost(
            date=date(2026, 1, 1),
            total_cost=100.0,
            breakdown=[
                CostBreakdown(service='EC2', amount=100.0, unit='USD')
            ]
        )
    ]
    mock_get_daily_costs.return_value = mock_daily_costs
    
    response = client.get("/api/v1/costs/daily?start_date=2026-01-01&end_date=2026-01-02")
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]['total_cost'] == 100.0


@patch('backend.services.cost_analyzer.CostAnalyzerService.get_monthly_cost')
def test_get_monthly_cost(mock_get_monthly_cost, client):
    """Testa endpoint de custo mensal"""
    from backend.models.cost import MonthlyCost, CostBreakdown
    
    mock_monthly_cost = MonthlyCost(
        year=2026,
        month=1,
        total_cost=3000.0,
        breakdown=[
            CostBreakdown(service='EC2', amount=2000.0, unit='USD'),
            CostBreakdown(service='RDS', amount=1000.0, unit='USD')
        ],
        forecast=6500.0
    )
    mock_get_monthly_cost.return_value = mock_monthly_cost
    
    response = client.get("/api/v1/costs/monthly?year=2026&month=1")
    
    assert response.status_code == 200
    data = response.json()
    assert data['year'] == 2026
    assert data['month'] == 1
    assert data['total_cost'] == 3000.0
    assert data['forecast'] == 6500.0


@patch('backend.services.cost_analyzer.CostAnalyzerService.check_cost_alerts')
def test_get_cost_alerts(mock_check_alerts, client):
    """Testa endpoint de alertas"""
    from backend.models.cost import CostAlert
    
    mock_alerts = [
        CostAlert(
            alert_id='alert-1',
            timestamp=datetime.now(),
            alert_type='daily_threshold',
            threshold=1000.0,
            current_value=1500.0,
            percentage=150.0,
            message='Custo excedeu limite',
            severity='warning'
        )
    ]
    mock_check_alerts.return_value = mock_alerts
    
    response = client.get("/api/v1/costs/alerts")
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]['alert_type'] == 'daily_threshold'


@patch('backend.services.cost_analyzer.CostAnalyzerService.get_optimization_recommendations')
def test_get_optimizations(mock_get_recommendations, client):
    """Testa endpoint de recomendações"""
    from backend.models.cost import CostOptimization
    
    mock_recommendations = [
        CostOptimization(
            recommendation_id='rec-1',
            resource_type='EC2',
            resource_id='i-123',
            current_cost=200.0,
            estimated_savings=50.0,
            recommendation_type='rightsizing',
            description='Reduzir tamanho da instância',
            action_required='Alterar de t3.large para t3.medium',
            priority='high'
        )
    ]
    mock_get_recommendations.return_value = mock_recommendations
    
    response = client.get("/api/v1/costs/optimizations")
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]['estimated_savings'] == 50.0


def test_api_documentation(client):
    """Testa se documentação OpenAPI está disponível"""
    response = client.get("/docs")
    assert response.status_code == 200
    
    response = client.get("/openapi.json")
    assert response.status_code == 200
