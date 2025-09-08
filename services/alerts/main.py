from fastapi import FastAPI, APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import redis
import json
import os
from datetime import datetime

"""
Configuración de la conexión a Redis para almacenar alertas.
"""
REDIS_URL = os.getenv("REDIS_URL", "redis://alerts-db:6379")
redis_client = redis.from_url(REDIS_URL, decode_responses=True)

app = FastAPI(title="Alerts Service")
router = APIRouter()

"""
Modelos Pydantic para manejar la información de las alertas.
"""
class Alert(BaseModel):
    id: str
    title: str
    message: str
    priority: str  # "low", "medium", "high", "critical"
    created_at: str
    is_read: bool = False

class AlertCreate(BaseModel):
    title: str
    message: str
    priority: str = "medium"

@app.get("/")
def read_root():
    return {"message": "Servicio de alertas en funcionamiento."}

@app.get("/health")
def health_check():
    return {"status": "ok"}

@router.post("/alerts/", response_model=Alert)
async def create_alert(alert: AlertCreate):
    alert_id = f"alert:{datetime.now().timestamp()}"
    alert_data = {
        "id": alert_id,
        "title": alert.title,
        "message": alert.message,
        "priority": alert.priority,
        "created_at": datetime.now().isoformat(),
        "is_read": "False"
    }
    
    # Guardar la alerta en Redis
    redis_client.hset(alert_id, mapping=alert_data)
    redis_client.lpush("alerts:list", alert_id)
    
    return Alert(**alert_data)

@router.get("/alerts/", response_model=List[Alert])
async def get_alerts(limit: int = 10):
    alert_ids = redis_client.lrange("alerts:list", 0, limit - 1)
    alerts = []
    
    for alert_id in alert_ids:
        alert_data = redis_client.hgetall(alert_id)
        if alert_data:
            alert_data["is_read"] = alert_data.get("is_read") == "True"
            alerts.append(Alert(**alert_data))
    
    return alerts

@router.get("/alerts/{alert_id}", response_model=Alert)
async def get_alert(alert_id: str):
    alert_data = redis_client.hgetall(alert_id)
    if not alert_data:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    alert_data["is_read"] = alert_data.get("is_read") == "True"
    return Alert(**alert_data)

@router.put("/alerts/{alert_id}/read")
async def mark_alert_as_read(alert_id: str):
    if not redis_client.exists(alert_id):
        raise HTTPException(status_code=404, detail="Alert not found")
    
    redis_client.hset(alert_id, "is_read", "True")
    return {"message": "Alert marked as read"}

# Include the router in the main application
app.include_router(router, prefix="/api/v1")

