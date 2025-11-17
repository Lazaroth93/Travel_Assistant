"""
Herramientas para el asistente de viaje.
Incluye búsqueda de destinos, actividades y recomendaciones usando LLM (Grok/OpenAI).
"""

from typing import Optional
import json
from app.services.llm_service import llm_service


def search_destinations(query: str, budget: Optional[str] = None) -> dict:
    """
    Busca destinos disponibles basado en un query y presupuesto opcional usando LLM.
    
    Args:
        query: Palabra clave para buscar (ej: "playa", "montaña", "ciudad")
        budget: Presupuesto opcional ("bajo", "medio", "alto")
    
    Returns:
        Diccionario con destinos encontrados
    """
    try:
        budget_text = f" con presupuesto {budget}" if budget else ""
        result = llm_service.search_destinations(f"{query}{budget_text}", max_results=5)
        
        return {
            "status": "success",
            "query": query,
            "budget": budget,
            "results": result,
            "provider": llm_service.provider
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Error al buscar destinos: {str(e)}",
            "query": query
        }


def get_activities(destination: str, activity_type: Optional[str] = None) -> dict:
    """
    Obtiene actividades disponibles para un destino específico usando LLM.
    
    Args:
        destination: Nombre del destino
        activity_type: Tipo de actividad opcional (cultural, leisure, dining, etc.)
    
    Returns:
        Lista de actividades recomendadas
    """
    try:
        result = llm_service.get_activities(destination, activity_type)
        
        return {
            "status": "success",
            "destination": destination,
            "activity_type": activity_type,
            "activities": result,
            "provider": llm_service.provider
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Error al obtener actividades: {str(e)}",
            "destination": destination
        }


def get_destination_info(destination: str) -> dict:
    """
    Obtiene información detallada de un destino usando LLM.
    
    Args:
        destination: Nombre del destino
    
    Returns:
        Información completa del destino
    """
    try:
        result = llm_service.get_destination_info(destination)
        
        return {
            "status": "success",
            "destination": destination,
            "information": result,
            "provider": llm_service.provider
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Error al obtener información del destino: {str(e)}",
            "destination": destination
        }


def get_travel_recommendation(budget: str, duration_days: int, preferences: str) -> dict:
    """
    Genera una recomendación de viaje personalizada usando LLM.
    
    Args:
        budget: Presupuesto ("bajo", "medio", "alto")
        duration_days: Duración del viaje en días
        preferences: Preferencias del viajero (ej: "playa, cultural, aventura")
    
    Returns:
        Recomendación personalizada
    """
    try:
        result = llm_service.generate_travel_recommendation(
            budget=budget,
            duration_days=duration_days,
            preferences=preferences
        )
        
        return {
            "status": "success",
            "budget": budget,
            "duration_days": duration_days,
            "preferences": preferences,
            "recommendation": result,
            "provider": llm_service.provider
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Error al generar recomendación: {str(e)}",
            "budget": budget,
            "preferences": preferences
        }


# Exportar funciones como herramientas
tools = {
    "search_destinations": search_destinations,
    "get_activities": get_activities,
    "get_destination_info": get_destination_info,
    "get_travel_recommendation": get_travel_recommendation
}
