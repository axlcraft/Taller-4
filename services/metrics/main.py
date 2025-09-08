from fastapi import FastAPI, APIRouter, HTTPException, Depends
from contextlib import asynccontextmanager
import os

"""
Importar el módulo de base de datos y los modelos necesarios para el microservicio de métricas.
"""
from database_sql import create_db_and_tables, get_db
import models

# Configuración de la URL de la base de datos desde las variables de entorno
DATABASE_URL = os.getenv("DATABASE_URL")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Inicializa la base de datos al arrancar el servicio
    create_db_and_tables()  
    yield
    # Aquí puedes agregar lógica para cuando el servicio se detenga

app = FastAPI(lifespan=lifespan)

router = APIRouter()

@app.get("/")
def read_root():
    return {"message": "Servicio de métricas en funcionamiento."}

@app.get("/health")
def health_check():
    """
    Endpoint para verificar el estado del servicio de métricas.
    """
    return {"status": "ok"}

# Endpoints for health metrics
@router.post("/metrics/", response_model=models.MetricsRead)
async def create_metric(metric: models.MetricsCreate, db = Depends(get_db)):
    db_metric = models.Metrics(
        systolic_pressure=metric.systolic_pressure,
        diastolic_pressure=metric.diastolic_pressure,
        heart_rate=metric.heart_rate,
        weight=metric.weight
    )
    db.add(db_metric)
    db.commit()
    db.refresh(db_metric)
    return db_metric

@router.get("/metrics/", response_model=list[models.MetricsRead])
async def get_metrics(skip: int = 0, limit: int = 100, db = Depends(get_db)):
    metrics = db.query(models.Metrics).offset(skip).limit(limit).all()
    return metrics

@router.get("/metrics/{metric_id}", response_model=models.MetricsRead)
async def get_metric(metric_id: int, db = Depends(get_db)):
    metric = db.query(models.Metrics).filter(models.Metrics.id == metric_id).first()
    if metric is None:
        raise HTTPException(status_code=404, detail="Metric not found")
    return metric

# Include the router in the main application
app.include_router(router, prefix="/api/v1") 

