from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from database import SessionLocal 
from models.Usuario import Usuario
from models.AccesoServicio import AccesoServicio
from models.Servicio import Servicio

# Dependencia
async def get_db():
    async with SessionLocal() as session:
        yield session

# Configuración
SECRET_KEY = "miClaveSecreta" 
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 1440
# Seguridad
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/authenticated")

# Funciones de hashing y JWT (no cambian, son independientes de la DB)
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# 3. Obtener usuario desde el token (MIGRADO)
async def get_current_user(
    token: str = Depends(oauth2_scheme), 
    db: AsyncSession = Depends(get_db)
    ):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No se pudo validar el token.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub") 
        if user_id is None:
            raise credentials_exception
        try:
            user_id = int(user_id)
        except ValueError:
            raise credentials_exception # ID no válido

    except JWTError:
        raise credentials_exception

    # Búsqueda en PostgreSQL usando SQLAlchemy
    result = await db.execute(select(Usuario).where(Usuario.id == user_id))
    user = result.scalars().first()
    
    if user is None:
        raise credentials_exception
        
    return user 

# Obtener usuario con empresa

from models.Empresa import Empresa

async def get_current_user_with_empresa(
    user: Usuario = Depends(get_current_user), 
    db: AsyncSession = Depends(get_db)
    ):
    
    empresa = None
    empresa_id = user.idEmpresa # Accediendo al campo ORM
    
    if empresa_id:
        # Búsqueda de la empresa en PostgreSQL
        result = await db.execute(select(Empresa).where(Empresa.id == empresa_id))
        empresa = result.scalars().first()
    
    # Devuelve la tupla de objetos ORM
    return user, empresa

async def check_user_service_access(
    servicio_nombre: str,  # El nombre del servicio que quieres validar
    user: Usuario = Depends(get_current_user), 
    db: AsyncSession = Depends(get_db)
):
    """
    Esta función verifica si el usuario tiene permiso ACTIVO para un 
    servicio específico en alguna empresa.
    """
    query = (
        select(AccesoServicio)
        .join(Servicio)
        .where(
            AccesoServicio.usuario_id == user.id,
            Servicio.nombre == servicio_nombre,
            AccesoServicio.estado == True,  # Tu "Interruptor" maestro
            Servicio.estado == "activo"     # El servicio global también debe estar activo
        )
    )
    
    result = await db.execute(query)
    acceso = result.scalars().first()

    if not acceso:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"No tienes acceso activo al servicio: {servicio_nombre}"
        )
    
    return acceso