from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import joinedload # Para cargar datos relacionados eficientemente
from database import SessionLocal
from models.Usuario import Usuario
from models.AccesoServicio import AccesoServicio # Nueva tabla
from auth.auth import verify_password, create_access_token, get_current_user

router = APIRouter()

# Dependency (usando la de tu archivo database o definida aquí)
async def get_db():
    async with SessionLocal() as session:
        yield session
        
class LoginRequest(BaseModel):
    username: str
    password: str
    
@router.post("/authenticated")
async def login_json(data: LoginRequest, db: AsyncSession = Depends(get_db)):
    # 1. Buscar al usuario
    result = await db.execute(select(Usuario).where(Usuario.email == data.username))
    usuario = result.scalars().first()

    if not usuario or not verify_password(data.password, usuario.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales incorrectas",
        )

    # 2. Buscar accesos activos en la tabla intermedia
    # Usamos joinedload para traer los datos de la Empresa y el Servicio en una sola consulta
    result_accesos = await db.execute(
        select(AccesoServicio)
        .options(joinedload(AccesoServicio.empresa), joinedload(AccesoServicio.servicio))
        .where(AccesoServicio.usuario_id == usuario.id, AccesoServicio.estado == True)
    )
    accesos = result_accesos.scalars().all()

    # Si no tiene ningún acceso activo, podrías decidir si dejarlo entrar o no
    if not accesos:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuario sin servicios activos asignados"
        )

    # 3. Generar Token
    access_token = create_access_token(data={"sub": str(usuario.id)})

    # 4. Preparar respuesta con la lista de servicios/empresas permitidas
    servicios_permitidos = [
        {
            "empresa_id": a.empresa.id,
            "empresa_nombre": a.empresa.nombre,
            "servicio_id": a.servicio.id,
            "servicio_nombre": a.servicio.nombre,
            "url": a.servicio.url
        } for a in accesos
    ]

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": usuario.id,
            "email": usuario.email,
            "nombre": usuario.nombre,
            "role": usuario.role,
            "accesos": servicios_permitidos # El frontend ahora sabe a qué tiene permiso
        }
    }

# El endpoint verify-token debe usar el nuevo get_current_user
@router.get("/verify-token")
async def verify_token(
    current_user: Usuario = Depends(get_current_user), 
    db: AsyncSession = Depends(get_db)
):
    # Buscamos sus accesos actuales para refrescar la info en el frontend
    result = await db.execute(
        select(AccesoServicio)
        .options(joinedload(AccesoServicio.empresa))
        .where(AccesoServicio.usuario_id == current_user.id, AccesoServicio.estado == True)
    )
    accesos = result.scalars().all()

    return {
        "valid": True,
        "user": {
            "id": current_user.id,
            "nombre": current_user.nombre,
            "email": current_user.email,
            "role": current_user.role,
            "empresas_activas": list(set([a.empresa.nombre for a in accesos]))
        }
    }