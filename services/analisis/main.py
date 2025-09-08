from fastapi import FastAPI, APIRouter, HTTPException
from sqlalchemy import create_engine, Column, Integer, Float, DateTime, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from pydantic import BaseModel
from typing import List
import os
from datetime import datetime

"""
Configuración de la base de datos y definición del modelo principal.
"""
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@analisis-db:5432/analisis_db")

engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Modelo para guardar los resultados de análisis de métricas
class MetricsAnalysis(Base):
    __tablename__ = "metrics_analysis"

    id = Column(Integer, primary_key=True, autoincrement=True)
    avg_systolic = Column(Float)
    avg_diastolic = Column(Float)
    avg_heart_rate = Column(Float)
    avg_weight = Column(Float)
    analysis_date = Column(DateTime, default=datetime.utcnow)

# Crear las tablas en la base de datos si no existen
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Analisis Service")
router = APIRouter()

"""
Modelo Pydantic para devolver los resultados de análisis por la API.
"""
class AnalysisResult(BaseModel):
    id: int
    avg_systolic: float
    avg_diastolic: float
    avg_heart_rate: float
    avg_weight: float
    analysis_date: datetime

    class Config:
        from_attributes = True

@app.get("/")
def read_root():
    return {"message": "Servicio de análisis en funcionamiento."}

@app.get("/health")
def health_check():
    return {"status": "ok"}

@router.get("/analysis/", response_model=List[AnalysisResult])
async def get_analysis():
    db = SessionLocal()
    try:
        analysis = db.query(MetricsAnalysis).all()
        return analysis
    finally:
        db.close()

@router.post("/analysis/generate", response_model=AnalysisResult)
async def generate_analysis():
    db = SessionLocal()
    try:
        # Aquí se genera un análisis de ejemplo. En una versión real, se obtendrían datos del microservicio de métricas.
        new_analysis = MetricsAnalysis(
            avg_systolic=120.0,
            avg_diastolic=80.0,
            avg_heart_rate=75.0,
            avg_weight=70.0
        )
        db.add(new_analysis)
        db.commit()
        db.refresh(new_analysis)
        return new_analysis
    finally:
        db.close()

# Include the router in the main application
app.include_router(router, prefix="/api/v1")

