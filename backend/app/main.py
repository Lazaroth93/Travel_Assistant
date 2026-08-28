"""
API FastAPI para el asistente de viaje.
Proporciona endpoints para interactuar con el agente LangGraph.
Implementación con principios SOLID y código limpio.
"""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import chat, health, multi_agent, system, travel
from app.core.config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    """Crea y configura la aplicación FastAPI con sus routers."""
    app = FastAPI(
        title=settings.API_TITLE,
        description="API para el asistente de viaje con LangGraph",
        version=settings.API_VERSION,
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Routers
    app.include_router(health.router)
    app.include_router(system.router)
    app.include_router(travel.router)
    app.include_router(multi_agent.router)
    app.include_router(chat.router)

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.SERVER_HOST, port=settings.SERVER_PORT)
