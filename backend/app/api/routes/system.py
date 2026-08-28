"""Router de configuración del sistema: LLM y herramientas disponibles."""

from fastapi import APIRouter

from app.core.config import settings
from app.services.llm_service import llm_service

router = APIRouter(prefix="/api", tags=["system"])


@router.get("/available-tools")
async def get_available_tools():
    """
    Lista todas las herramientas disponibles en el agente.

    **Respuesta:**
    Información de herramientas y sus parámetros
    """
    tools_info = [
        {
            "name": "search_destinations",
            "description": "Busca destinos disponibles",
            "parameters": ["query", "budget"]
        },
        {
            "name": "get_activities",
            "description": "Obtiene actividades de un destino",
            "parameters": ["destination", "activity_type"]
        },
        {
            "name": "get_destination_info",
            "description": "Información detallada de un destino",
            "parameters": ["destination"]
        },
        {
            "name": "get_travel_recommendation",
            "description": "Recomendaciones personalizadas",
            "parameters": ["budget", "duration_days", "preferences"]
        },
        {
            "name": "request_human_approval",
            "description": "Solicita aprobación humana (human-in-the-loop)",
            "parameters": ["action_description"]
        }
    ]

    return {
        "success": True,
        "tools_count": len(tools_info),
        "tools": tools_info
    }


@router.get("/llm/config")
async def get_llm_config():
    """Obtiene la configuración actual del LLM"""
    return {
        "provider": settings.LLM_PROVIDER,
        "model": llm_service.model,
        "temperature": llm_service.temperature,
        "max_tokens": llm_service.max_tokens,
        "api_key_configured": llm_service.api_key is not None and len(llm_service.api_key) > 0,
        "endpoint": llm_service.endpoints.get(settings.LLM_PROVIDER)
    }


@router.post("/llm/test")
async def test_llm():
    """Prueba la conexión con el LLM"""
    messages = [
        {
            "role": "system",
            "content": "You are a helpful travel assistant."
        },
        {
            "role": "user",
            "content": "Say hello and tell me you're ready to help with travel planning. Keep it brief."
        }
    ]

    result = llm_service.chat_completion(messages)

    return {
        "success": "error" not in result,
        "response": result
    }