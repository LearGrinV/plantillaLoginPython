from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB
from database import Base

class Empresa(Base):
    __tablename__ = "empresas"
    __table_args__ = {"schema": "public"}  # ubicacion de las tablas
    
    id = Column(Integer, primary_key=True, index=True , autoincrement=True)
    nombre = Column(String, nullable=False)
    rut = Column(String, nullable=False)
    direccion = Column(String, nullable=False)
    telefono = Column(String, nullable=False)
    email = Column(String, nullable=False)
    estado = Column(Boolean, default=True)  # True = Activo, False = Deshabilitado
    
    