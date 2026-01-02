"""
Modo Demo - API com dados mockados para demonstração
Não requer credenciais AWS
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from datetime import datetime, date, timedelta
from typing import List
import random

app = FastAPI(
    title="FinOps AWS - Demo Mode",
    version="1.0.0",
    description="Modo demonstração com dados mockados"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Mock Data
MOCK_EVENTS = [
    {
        "event_id": f"evt-{i}",
        "event_time": (datetime.now() - timedelta(hours=random.randint(1, 24))).isoformat(),
        "event_type": random.choice(["Create", "Modify", "Delete"]),
        "event_name": random.choice(["RunInstances", "CreateBucket", "CreateTable", "CreateFunction"]),
        "resource_type": random.choice(["EC2", "S3", "RDS", "Lambda", "DynamoDB"]),
        "resource_id": f"i-{random.randint(1000, 9999)}",
        "user_name": random.choice(["john.doe", "maria.silva", "admin"]),
        "region": random.choice(["us-east-1", "us-west-2", "eu-west-1"]),
    }
    for i in range(50)
]

MOCK_COSTS = {
    "EC2": 1850.25,
    "RDS": 1203.80,
    "S3": 775.50,
    "Lambda": 328.45,
    "DynamoDB": 129.50
}

MOCK_RECOMMENDATIONS = [
    {
        "id": "rec-1",
        "type": "rightsizing",
        "resource": "EC2 i-0abc123def456",
        "current_cost": 252.00,
        "savings": 126.50,
        "priority": "high",
        "description": "Instância t3.xlarge com utilização média de 18%",
        "action": "Alterar de t3.xlarge → t3.large"
    },
    {
        "id": "rec-2",
        "type": "reserved",
        "resource": "EC2 Instances",
        "current_cost": 1560.00,
        "savings": 485.00,
        "priority": "high",
        "description": "5 instâncias t3.medium rodando 24/7",
        "action": "Comprar 5x t3.medium RIs (1 ano)"
    },
    {
        "id": "rec-3",
        "type": "unused",
        "resource": "RDS prod-database",
        "current_cost": 820.00,
        "savings": 328.00,
        "priority": "medium",
        "description": "500GB provisionados, apenas 120GB em uso",
        "action": "Reduzir storage de 500GB → 200GB"
    },
    {
        "id": "rec-4",
        "type": "unused",
        "resource": "Elastic IPs",
        "current_cost": 108.00,
        "savings": 108.00,
        "priority": "medium",
        "description": "3 Elastic IPs não associados",
        "action": "Liberar Elastic IPs não utilizados"
    },
    {
        "id": "rec-5",
        "type": "optimization",
        "resource": "S3 logs-archive",
        "current_cost": 384.00,
        "savings": 192.50,
        "priority": "low",
        "description": "2.5TB sem lifecycle policy",
        "action": "Configurar transição para Glacier"
    }
]


@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve a página demo"""
    import os
    html_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend", "demo.html")
    with open(html_path, "r", encoding="utf-8") as f:
        return f.read()


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "mode": "demo",
        "message": "Modo demonstração - Dados mockados"
    }


@app.get("/api/v1/dashboard/overview")
async def dashboard_overview():
    """Dashboard overview com dados mockados"""
    return {
        "monthly_total": 4287.50,
        "monthly_forecast": 6850.00,
        "yesterday_cost": 285.50,
        "recent_events_count": 127,
        "active_alerts_count": 2,
        "optimization_opportunities": 5,
        "potential_savings": 1240.00,
        "top_services": [
            {"service": "Amazon EC2", "amount": 1850.25},
            {"service": "Amazon RDS", "amount": 1203.80},
            {"service": "Amazon S3", "amount": 775.50},
            {"service": "AWS Lambda", "amount": 328.45},
            {"service": "Amazon DynamoDB", "amount": 129.50}
        ]
    }


@app.get("/api/v1/events")
async def get_events(limit: int = 20):
    """Lista eventos mockados"""
    return MOCK_EVENTS[:limit]


@app.get("/api/v1/events/statistics")
async def event_statistics():
    """Estatísticas de eventos"""
    by_type = {}
    by_resource = {}
    by_region = {}
    
    for event in MOCK_EVENTS:
        by_type[event["event_type"]] = by_type.get(event["event_type"], 0) + 1
        by_resource[event["resource_type"]] = by_resource.get(event["resource_type"], 0) + 1
        by_region[event["region"]] = by_region.get(event["region"], 0) + 1
    
    return {
        "total": len(MOCK_EVENTS),
        "by_type": by_type,
        "by_resource": by_resource,
        "by_region": by_region
    }


@app.get("/api/v1/costs/daily")
async def daily_costs():
    """Custos diários mockados"""
    costs = []
    for i in range(7):
        day = date.today() - timedelta(days=i)
        costs.append({
            "date": day.isoformat(),
            "total_cost": random.uniform(200, 350),
            "breakdown": [
                {"service": svc, "amount": random.uniform(50, 200)}
                for svc in ["EC2", "RDS", "S3"]
            ]
        })
    return costs


@app.get("/api/v1/costs/monthly")
async def monthly_cost():
    """Custo mensal mockado"""
    return {
        "year": 2026,
        "month": 1,
        "total_cost": 4287.50,
        "forecast": 6850.00,
        "breakdown": [
            {"service": svc, "amount": amt}
            for svc, amt in MOCK_COSTS.items()
        ]
    }


@app.get("/api/v1/costs/alerts")
async def cost_alerts():
    """Alertas mockados"""
    return [
        {
            "alert_id": "alert-1",
            "timestamp": datetime.now().isoformat(),
            "alert_type": "daily_threshold",
            "threshold": 200.0,
            "current_value": 285.50,
            "percentage": 142.75,
            "message": "Custo diário de $285.50 excedeu limite de $200.00",
            "severity": "warning"
        },
        {
            "alert_id": "alert-2",
            "timestamp": datetime.now().isoformat(),
            "alert_type": "monthly_forecast",
            "threshold": 6000.0,
            "current_value": 6850.0,
            "percentage": 114.17,
            "message": "Previsão mensal de $6,850.00 excederá limite de $6,000.00",
            "severity": "warning"
        }
    ]


@app.get("/api/v1/costs/optimizations")
async def optimizations():
    """Recomendações de otimização mockadas"""
    return MOCK_RECOMMENDATIONS


@app.get("/api/v1/costs/by-service")
async def costs_by_service():
    """Custos por serviço"""
    return MOCK_COSTS


if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*60)
    print("🎭 FinOps AWS - MODO DEMONSTRAÇÃO")
    print("="*60)
    print("\n📊 Dashboard disponível em:")
    print("   → http://localhost:8001")
    print("\n📚 API Docs disponível em:")
    print("   → http://localhost:8001/docs")
    print("\n⚠️  IMPORTANTE: Este é um modo demo com dados mockados!")
    print("   Para usar dados reais, configure AWS e use backend/api/main.py")
    print("\n" + "="*60 + "\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8001)
