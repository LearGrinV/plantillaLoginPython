from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from models import * 
from contextlib import asynccontextmanager
from database import engine, Base

# Función dencargada de la migraciones de las tablas 
async def create_db_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        print("✅ ¡Tablas de PostgreSQL creadas exitosamente!")

# Define el contexto asíncrono de la aplicación
@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_tables()
    yield

app = FastAPI(lifespan=lifespan)

origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from routes import router
app.include_router(router)

