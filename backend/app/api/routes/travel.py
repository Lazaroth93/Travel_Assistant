"""Router de endpoints de viaje: destinos, actividades, información y recomendaciones."""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, HTTPException

from app.agents.travel_agent import invoke_agent
from app.core.state import agent_state
from app.schemas.travel import (
    EnrichedTravelRequest,
    GetActivitiesRequest,
    GetDestinationInfoRequest,
    GetTravelRecommendationRequest,
    SearchDestinationsRequest,
)
from app.services.environment import resolve_location_context

router = APIRouter(prefix="/api", tags=["travel"])


@router.post("/search-destinations")
async def search_destinations_endpoint(request: SearchDestinationsRequest):
    """
    Endpoint para buscar destinos usando LangGraph.

    **Parámetros:**
    - query: Palabra clave de búsqueda
    - budget: Presupuesto opcional

    **Respuesta:**
    Destinos encontrados con detalles
    """
    try:
        budget_text = f" con presupuesto {request.budget}" if request.budget else ""
        query = f"Busca destinos de tipo: {request.query}{budget_text}"

        result = invoke_agent(query)
        response_text = result.get("result", "No se encontraron resultados.")

        agent_state["execution_log"].append({
            "action": "search_destinations",
            "query": request.query,
            "budget": request.budget,
            "timestamp": datetime.now().isoformat()
        })

        return {
            "success": True,
            "data": {
                "status": "success",
                "query": request.query,
                "budget": request.budget,
                "results": response_text,
                "provider": "langgraph"
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/get-activities")
async def get_activities_endpoint(request: GetActivitiesRequest):
    """
    Endpoint para obtener actividades usando LangGraph.

    **Parámetros:**
    - destination: Nombre del destino
    - activity_type: Tipo de actividad (opcional)

    **Respuesta:**
    Actividades disponibles para el destino
    """
    try:
        activity_text = f" de tipo {request.activity_type}" if request.activity_type else ""
        query = f"Dame actividades para {request.destination}{activity_text}"

        result = invoke_agent(query)
        response_text = result.get("result", "No se encontraron actividades.")

        agent_state["execution_log"].append({
            "action": "get_activities",
            "destination": request.destination,
            "activity_type": request.activity_type,
            "timestamp": datetime.now().isoformat()
        })

        return {
            "success": True,
            "data": {
                "status": "success",
                "destination": request.destination,
                "activities": response_text,
                "provider": "langgraph"
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/get-destination-info")
async def get_destination_info_endpoint(request: GetDestinationInfoRequest):
    """
    Endpoint para obtener información detallada usando LangGraph.

    **Parámetros:**
    - destination: Nombre del destino

    **Respuesta:**
    Información completa del destino
    """
    try:
        query = f"Dame información detallada sobre {request.destination}"

        result = invoke_agent(query)
        response_text = result.get("result", "No se encontró información.")

        agent_state["execution_log"].append({
            "action": "get_destination_info",
            "destination": request.destination,
            "timestamp": datetime.now().isoformat()
        })

        return {
            "success": True,
            "data": {
                "status": "success",
                "destination": request.destination,
                "information": response_text,
                "provider": "langgraph"
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/get-recommendation")
async def get_recommendation_endpoint(request: GetTravelRecommendationRequest):
    """
    Endpoint para obtener recomendaciones usando LangGraph con human-in-the-loop.

    **Parámetros:**
    - budget: Presupuesto (bajo, medio, alto)
    - duration_days: Duración del viaje en días
    - preferences: Preferencias personales

    **Respuesta:**
    Destinos recomendados - puede requerir aprobación humana
    """
    try:
        query = (
            f"Recomiéndame destinos para un viaje de {request.duration_days} días "
            f"con presupuesto {request.budget} y preferencias: {request.preferences}"
        )

        result = invoke_agent(query)

        if result.get("approval_required"):
            pending_approval = result.get("pending_approval", {})
            agent_state["pending_approvals"][f"rec_{datetime.now().timestamp()}"] = pending_approval

            return {
                "success": True,
                "requires_approval": True,
                "approval_info": pending_approval,
                "message": "Esta acción requiere aprobación humana"
            }

        response_text = result.get("result", "No se generaron recomendaciones.")

        agent_state["execution_log"].append({
            "action": "get_recommendation",
            "budget": request.budget,
            "duration_days": request.duration_days,
            "preferences": request.preferences,
            "timestamp": datetime.now().isoformat()
        })

        return {
            "success": True,
            "data": {
                "status": "success",
                "recommendation": response_text,
                "provider": "langgraph"
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/get-personalized-recommendation")
async def get_personalized_recommendation(request: EnrichedTravelRequest):
    """
    Endpoint mejorado para obtener recomendaciones con contexto completo.

    Utiliza:
    - Información del usuario (preferencias, restricciones)
    - Ubicación actual y clima
    - Hora y estación del año
    - Contexto enriquecido para el LLM
    """
    try:
        weather_info = request.current_weather or {}
        enriched_prompt = f"""
CONTEXTO DEL USUARIO:
- Ubicación actual: Latitud {request.user_latitude}, Longitud {request.user_longitude}
- Clima actual: {weather_info.get('temperature')}°C, {weather_info.get('description', 'N/A')}
- Hora actual: {request.current_time}
- Estación: {request.current_season}

INFORMACIÓN DEL VIAJERO:
- Propósito del viaje: {request.travel_purpose}
- Presupuesto: {request.budget}
- Duración: {request.duration_days} días
- Estilo de viaje: {request.travel_style}
- Número de viajeros: {request.num_travelers}
- Tipo de grupo: {request.group_type}
- Rango de edad: {request.age_group}

PREFERENCIAS:
- Actividades preferidas: {', '.join(request.activity_preferences)}
- Preferencia de clima: {request.climate_preference}

RESTRICCIONES:
- Restricciones dietéticas: {request.dietary_restrictions or 'Ninguna'}
- Restricciones de movilidad: {request.mobility_restrictions or 'Ninguna'}
- Requisitos de visa: {request.visa_requirements or 'Ninguno'}

Por favor, recomienda 3 destinos perfectos que cumplan con estos criterios.
Para cada destino, proporciona:
1. Nombre del destino
2. Por qué es perfecto para este viajero (considerando su ubicación y clima actual)
3. Actividades principales recomendadas
4. Presupuesto estimado para {request.duration_days} días
5. Mejor época para visitarlo
6. Información de clima esperado
7. Consejos especiales (visa, salud, transporte)
8. Comparación con el clima actual del usuario

Formatea la respuesta de manera clara y estructurada.
        """

        result = invoke_agent(enriched_prompt)

        if result.get("approval_required"):
            pending_approval = result.get("pending_approval", {})
            action_id = f"personalized_{datetime.now().timestamp()}"
            agent_state["pending_approvals"][action_id] = {
                **pending_approval,
                "context": {
                    "travel_purpose": request.travel_purpose,
                    "budget": request.budget,
                    "duration_days": request.duration_days,
                    "location": (request.user_latitude, request.user_longitude),
                    "weather": weather_info
                }
            }

            return {
                "success": True,
                "requires_approval": True,
                "action_id": action_id,
                "approval_info": pending_approval,
                "message": "Esta recomendación personalizada requiere aprobación humana"
            }

        response_text = result.get("result", "No se generaron recomendaciones.")

        agent_state["execution_log"].append({
            "action": "personalized_recommendation",
            "user_location": (request.user_latitude, request.user_longitude),
            "travel_purpose": request.travel_purpose,
            "budget": request.budget,
            "duration_days": request.duration_days,
            "travel_style": request.travel_style,
            "activity_preferences": request.activity_preferences,
            "context_enrichment": {
                "weather": weather_info,
                "time": request.current_time,
                "season": request.current_season
            },
            "timestamp": datetime.now().isoformat()
        })

        return {
            "success": True,
            "data": {
                "status": "success",
                "recommendations": response_text,
                "context_used": {
                    "location": (request.user_latitude, request.user_longitude),
                    "weather": weather_info,
                    "time": request.current_time,
                    "season": request.current_season
                },
                "provider": "langgraph_enriched"
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/get-user-context")
async def get_user_context_from_browser(
    latitude: Optional[float] = None,
    longitude: Optional[float] = None
):
    """
    Endpoint que recopila todo el contexto del usuario.
    Recibe ubicación del navegador y añade clima + hora + estación.

    Si no se proporciona ubicación, intenta obtenerla por IP.
    """
    try:
        context = await resolve_location_context(latitude, longitude)
        return {
            "success": True,
            "context": context
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))