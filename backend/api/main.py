"""
API FastAPI para Ferramenta FinOps AWS
"""
from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, RedirectResponse
from datetime import datetime, date, timedelta
from typing import List, Optional
import structlog

from config.settings import get_settings
from models.event import AWSEvent, EventFilter, ResourceType, EventType
from models.cost import (
    DailyCost, MonthlyCost, CostAlert, CostOptimization, BudgetStatus
)
from services.event_tracker import EventTrackerService
from services.cost_analyzer import CostAnalyzerService

# Configuração de logging
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ]
)

logger = structlog.get_logger()

# Inicializa FastAPI (settings serão carregados em startup)
app = FastAPI(
    title="FinOps AWS Tool",
    version="1.0.0",
    description="API completa para FinOps na AWS",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS temporário até carregar settings
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Carrega settings no startup"""
    app.state.settings = get_settings()
    logger.info("app_started", profile=app.state.settings.aws_profile)

# Dependências
def get_event_tracker():
    return EventTrackerService()

def get_cost_analyzer():
    return CostAnalyzerService()


# Root endpoint - Dashboard
@app.get("/", response_class=HTMLResponse)
async def root():
    """Página inicial com dashboard FinOps"""
    html_content = """
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>FinOps AWS Tool</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                align-items: center;
                justify-content: center;
                color: #333;
            }
            .container {
                background: white;
                border-radius: 20px;
                box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                padding: 50px;
                max-width: 800px;
                width: 90%;
                text-align: center;
            }
            h1 {
                font-size: 3em;
                margin-bottom: 20px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-clip: text;
            }
            .subtitle {
                font-size: 1.2em;
                color: #666;
                margin-bottom: 40px;
            }
            .features {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 20px;
                margin: 40px 0;
            }
            .feature {
                padding: 20px;
                background: #f8f9fa;
                border-radius: 10px;
                border-left: 4px solid #667eea;
            }
            .feature h3 {
                color: #667eea;
                margin-bottom: 10px;
            }
            .feature p {
                color: #666;
                font-size: 0.9em;
            }
            .buttons {
                display: flex;
                gap: 20px;
                justify-content: center;
                margin-top: 40px;
            }
            .btn {
                padding: 15px 40px;
                border: none;
                border-radius: 50px;
                font-size: 1.1em;
                cursor: pointer;
                text-decoration: none;
                transition: all 0.3s;
                display: inline-block;
            }
            .btn-primary {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
            }
            .btn-primary:hover {
                transform: translateY(-2px);
                box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
            }
            .btn-secondary {
                background: white;
                color: #667eea;
                border: 2px solid #667eea;
            }
            .btn-secondary:hover {
                background: #667eea;
                color: white;
            }
            .status {
                display: inline-block;
                padding: 8px 20px;
                background: #10b981;
                color: white;
                border-radius: 20px;
                font-size: 0.9em;
                margin-bottom: 20px;
            }
            .profile-badge {
                background: #f59e0b;
                color: white;
                padding: 5px 15px;
                border-radius: 15px;
                font-size: 0.85em;
                display: inline-block;
                margin-top: 10px;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="status">✓ Sistema Online</div>
            <h1>🚀 FinOps AWS Tool</h1>
            <p class="subtitle">Ferramenta completa para gestão e otimização de custos AWS</p>
            <div class="profile-badge">📋 Profile: labfinops</div>
            
            <div class="features">
                <div class="feature">
                    <h3>📊 Custos</h3>
                    <p>Análise detalhada de custos diários e mensais com previsões</p>
                </div>
                <div class="feature">
                    <h3>🔍 Eventos</h3>
                    <p>Rastreamento de eventos AWS via CloudTrail</p>
                </div>
                <div class="feature">
                    <h3>⚡ Otimização</h3>
                    <p>Recomendações automáticas para redução de custos</p>
                </div>
                <div class="feature">
                    <h3>🚨 Alertas</h3>
                    <p>Notificações quando limites são excedidos</p>
                </div>
            </div>
            
            <div class="buttons">
                <a href="/docs" class="btn btn-primary">📚 Documentação da API</a>
                <a href="/health" class="btn btn-secondary">💚 Health Check</a>
            </div>
            
            <p style="margin-top: 40px; color: #999; font-size: 0.9em;">
                Acesse <strong>/docs</strong> para testar os endpoints da API
            </p>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


# Health Check
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": app.state.settings.api_version if hasattr(app.state, 'settings') else "1.0.0"
    }


# ==================== Events Endpoints ====================

@app.get("/api/v1/events", response_model=List[AWSEvent])
async def get_events(
    start_date: Optional[datetime] = Query(None, description="Data início"),
    end_date: Optional[datetime] = Query(None, description="Data fim"),
    event_type: Optional[EventType] = Query(None, description="Tipo de evento"),
    resource_type: Optional[ResourceType] = Query(None, description="Tipo de recurso"),
    region: Optional[str] = Query(None, description="Região AWS"),
    user_name: Optional[str] = Query(None, description="Nome do usuário"),
    limit: int = Query(100, ge=1, le=1000, description="Limite de resultados"),
    tracker: EventTrackerService = Depends(get_event_tracker)
):
    """
    Lista eventos AWS com filtros
    """
    try:
        filters = EventFilter(
            start_date=start_date,
            end_date=end_date,
            event_type=event_type,
            resource_type=resource_type,
            region=region,
            user_name=user_name
        )
        
        events = tracker.query_events(filters, limit=limit)
        
        logger.info("events_retrieved", count=len(events))
        
        return events
        
    except Exception as e:
        logger.error("error_getting_events", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/events/statistics")
async def get_event_statistics(
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    tracker: EventTrackerService = Depends(get_event_tracker)
):
    """
    Estatísticas de eventos
    """
    try:
        filters = EventFilter(start_date=start_date, end_date=end_date)
        events = tracker.query_events(filters, limit=1000)
        
        # Agrupa estatísticas
        stats = {
            "total": len(events),
            "by_type": {},
            "by_resource": {},
            "by_region": {},
            "by_user": {}
        }
        
        for event in events:
            # Por tipo
            stats["by_type"][event.event_type.value] = stats["by_type"].get(
                event.event_type.value, 0
            ) + 1
            
            # Por recurso
            stats["by_resource"][event.resource_type.value] = stats["by_resource"].get(
                event.resource_type.value, 0
            ) + 1
            
            # Por região
            stats["by_region"][event.region] = stats["by_region"].get(event.region, 0) + 1
            
            # Por usuário
            if event.user_name:
                stats["by_user"][event.user_name] = stats["by_user"].get(event.user_name, 0) + 1
        
        return stats
        
    except Exception as e:
        logger.error("error_getting_statistics", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Costs Endpoints ====================

@app.get("/api/v1/costs/daily", response_model=List[DailyCost])
async def get_daily_costs(
    start_date: date = Query(..., description="Data início"),
    end_date: date = Query(..., description="Data fim"),
    analyzer: CostAnalyzerService = Depends(get_cost_analyzer)
):
    """
    Custos diários
    """
    try:
        costs = analyzer.get_daily_costs(start_date, end_date)
        return costs
        
    except Exception as e:
        logger.error("error_getting_daily_costs", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/costs/monthly", response_model=MonthlyCost)
async def get_monthly_cost(
    year: int = Query(..., ge=2020, le=2030),
    month: int = Query(..., ge=1, le=12),
    analyzer: CostAnalyzerService = Depends(get_cost_analyzer)
):
    """
    Custo mensal completo
    """
    try:
        cost = analyzer.get_monthly_cost(year, month)
        return cost
        
    except Exception as e:
        logger.error("error_getting_monthly_cost", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/costs/current-month", response_model=MonthlyCost)
async def get_current_month_cost(
    analyzer: CostAnalyzerService = Depends(get_cost_analyzer)
):
    """
    Custo do mês atual
    """
    try:
        today = date.today()
        cost = analyzer.get_monthly_cost(today.year, today.month)
        return cost
        
    except Exception as e:
        logger.error("error_getting_current_month_cost", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/costs/by-tags")
async def get_costs_by_tags(
    tag_key: str = Query(..., description="Chave da tag"),
    start_date: date = Query(..., description="Data início"),
    end_date: date = Query(..., description="Data fim"),
    analyzer: CostAnalyzerService = Depends(get_cost_analyzer)
):
    """
    Custos agrupados por tag
    """
    try:
        costs = analyzer.get_cost_by_tags(start_date, end_date, tag_key)
        return costs
        
    except Exception as e:
        logger.error("error_getting_costs_by_tags", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/costs/alerts", response_model=List[CostAlert])
async def get_cost_alerts(
    analyzer: CostAnalyzerService = Depends(get_cost_analyzer)
):
    """
    Alertas de custo ativos
    """
    try:
        alerts = analyzer.check_cost_alerts()
        return alerts
        
    except Exception as e:
        logger.error("error_getting_alerts", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/costs/optimizations", response_model=List[CostOptimization])
async def get_optimizations(
    analyzer: CostAnalyzerService = Depends(get_cost_analyzer)
):
    """
    Recomendações de otimização de custos
    """
    try:
        recommendations = analyzer.get_optimization_recommendations()
        return recommendations
        
    except Exception as e:
        logger.error("error_getting_optimizations", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Dashboard Endpoints ====================

@app.get("/api/v1/dashboard/overview")
async def get_dashboard_overview(
    analyzer: CostAnalyzerService = Depends(get_cost_analyzer),
    tracker: EventTrackerService = Depends(get_event_tracker)
):
    """
    Overview completo para dashboard
    """
    try:
        today = date.today()
        yesterday = today - timedelta(days=1)
        
        # Custo mensal atual
        monthly_cost = analyzer.get_monthly_cost(today.year, today.month)
        
        # Custo de ontem
        yesterday_costs = analyzer.get_daily_costs(yesterday, today)
        yesterday_cost = yesterday_costs[0].total_cost if yesterday_costs else 0
        
        # Eventos recentes (últimas 24h)
        events_filter = EventFilter(
            start_date=datetime.now() - timedelta(days=1)
        )
        recent_events = tracker.query_events(events_filter, limit=50)
        
        # Alertas
        alerts = analyzer.check_cost_alerts()
        
        # Recomendações
        recommendations = analyzer.get_optimization_recommendations()
        
        # Top 5 serviços por custo
        top_services = sorted(
            monthly_cost.breakdown,
            key=lambda x: x.amount,
            reverse=True
        )[:5]
        
        return {
            "monthly_total": monthly_cost.total_cost,
            "monthly_forecast": monthly_cost.forecast,
            "yesterday_cost": yesterday_cost,
            "recent_events_count": len(recent_events),
            "active_alerts_count": len(alerts),
            "optimization_opportunities": len(recommendations),
            "potential_savings": sum(r.estimated_savings for r in recommendations),
            "top_services": [
                {"service": s.service, "amount": s.amount}
                for s in top_services
            ]
        }
        
    except Exception as e:
        logger.error("error_getting_dashboard_overview", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_debug
    )
