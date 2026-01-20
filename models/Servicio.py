from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB
from database import Base

class Servicio(Base):
    __tablename__ = "servicios"
    __table_args__ = {"schema": "public"}  # ubicacion de las tablas
    
    id = Column(Integer, primary_key=True, index=True , autoincrement=True)
    nombre = Column(String, nullable=False)
    url = Column(String, nullable=False)
    descripcion = Column(String, nullable=True)
    estado = Column(Boolean, default=True)  # True = Activo, False = Deshabilitado
