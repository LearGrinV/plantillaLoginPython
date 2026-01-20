from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
import os
from dotenv import load_dotenv
from typing import AsyncGenerator

# Cargar variables de entorno
load_dotenv()

# URL de conexión a la base de datos PostgreSQL con asyncpg
DATABASE_URL = os.getenv("POSTGRES_URI")

# Crear engine asíncrono
engine = create_async_engine(
    DATABASE_URL, 
    echo=True,
    pool_size=20, # Indica el tamaño de conexiones permitidas de manera permanente o asincrónica
    max_overflow=10, # Indica el número máximo de conexiones que se pueden crear y que no se han utilizado todavía
    pool_timeout=30, # Tiempo máximo en segundos para obtener una conexión del pool o de inficar el error
    pool_recycle=1800, # recicla los conexiones después de este tiempo (en segundos)
    pool_pre_ping=True # verifica si las conexiones están vivas antes de usarlas
    )

# Crear SessionLocal para obtener sesiones async
SessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# Base para modelos ORM
Base = declarative_base()

# Función para proveer sesión async en FastAPI con yield
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session
        
        
async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
