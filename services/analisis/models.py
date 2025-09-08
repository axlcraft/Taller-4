from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base
from datetime import datetime

from pydantic import BaseModel
from typing import Optional

# Define la base declarativa
Base = declarative_base()

"""
Modelos de datos para el microservicio de análisis.
Cada clase representa una tabla en la base de datos.
"""
class YourModel(Base):
    __tablename__ = "[nombre_de_tu_tabla]"

    # Campos principales del recurso
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Puedes agregar más columnas si tu recurso lo necesita
    # Ejemplo:
    # is_active = Column(Boolean, default=True)
    # foreign_key_id = Column(Integer, ForeignKey("otra_tabla.id"))

    def __repr__(self):
        return f"<YourModel(id={self.id}, name='{self.name}')>"

"""
Modelos Pydantic para validar datos en los endpoints de FastAPI.
"""
class YourModelBase(BaseModel):
    name: str
    description: Optional[str] = None
    # Agrega aquí los campos necesarios para crear o actualizar un recurso

class YourModelCreate(YourModelBase):
    pass

class YourModelRead(YourModelBase):
    id: int
    created_at: datetime
    
    class Config:
        orm_mode = True # Permite compatibilidad con ORM

