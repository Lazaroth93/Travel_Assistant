"""Router de salud y raíz del servicio."""

from fastapi import APIRouter

from app.core.config import settings

router = APIRouter(tags=["system"])


@router.get("/health")
async def health_check():
    """Verifica que la API esté funcionando"""
    return {
        "status": "healthy",
        "service": settings.API_TITLE,
        "version": settings.API_VERSION,
    }


@router.get("/")
async def root():
    """Endpoint raíz de la API"""
    return {
        "message": "Welcome to Travel Assistant API",
        "docs": "/docs",
        "health": "/health",
        "llm_config": "/api/llm/config",
    }