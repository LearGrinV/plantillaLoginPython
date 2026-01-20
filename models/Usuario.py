from sqlalchemy import Column, Integer, String, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from database import Base

class Usuario(Base):
    __tablename__ = "usuarios"
    __table_args__ = {"schema": "public"}  # ubicacion de las tablas
    
    id = Column(Integer, primary_key=True, index=True , autoincrement=True)
    nombre = Column(String, nullable=False)
    apellido = Column(String, nullable=False)
    email = Column(String, nullable=True)
    password = Column(String, nullable=False)
    role = Column(String, nullable=False)
    estado = Column(Boolean, default=True)  # True = Activo, False = Deshabilitado
