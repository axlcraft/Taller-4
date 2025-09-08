from sqlalchemy import Column, Float, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base #, relationship
from datetime import datetime

from pydantic import BaseModel, Field
# from typing import Optional

"""
Definición de la base de datos y modelos para el microservicio de métricas.
"""
Base = declarative_base()

# Modelo principal para guardar las métricas de salud
class Metrics(Base):
    __tablename__ = "metrics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    systolic_pressure = Column(Integer, nullable=True)
    diastolic_pressure = Column(Integer, nullable=True)
    heart_rate = Column(Integer, nullable=True)
    weight = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Si necesitas asociar métricas a usuarios, puedes usar la relación comentada abajo
    # user = relationship("User", back_populates="metrics")

    def __repr__(self):
        return f"<Metrics(id={self.id})>"

# Modelo base para validar los datos de entrada y salida
class MetricsBase(BaseModel):
    systolic_pressure: int = Field(..., ge=50, le=250)   
    diastolic_pressure: int = Field(..., ge=30, le=150) 
    heart_rate: int = Field(None, ge=30, le=220)        
    weight: float = Field(None, gt=0)                   

class MetricsCreate(MetricsBase):
    pass

class MetricsRead(MetricsBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
