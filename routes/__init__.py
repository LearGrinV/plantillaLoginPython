from fastapi import APIRouter

from .Login import router as login_router

router = APIRouter(prefix="/api")

router.include_router(login_router)
