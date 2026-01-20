from sqlalchemy import Column, Integer, String, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from database import Base

class AccesoServicio(Base):
    __tablename__ = "acceso_servicios"
    __table_args__ = {"schema": "public"}

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Llaves Foráneas
    usuario_id = Column(Integer, ForeignKey("public.usuarios.id"), nullable=False)
    empresa_id = Column(Integer, ForeignKey("public.empresas.id"), nullable=False)
    servicio_id = Column(Integer, ForeignKey("public.servicios.id"), nullable=False)
    
    estado = Column(Boolean, default=True)  # True = Activo, False = Acceso Denegado
    
    usuario = relationship("Usuario", backref="accesos")
    empresa = relationship("Empresa", backref="accesos")
    servicio = relationship("Servicio", backref="accesos")