"""
API FastAPI para el asistente de viaje.
Proporciona endpoints para interactuar con el agente LangGraph.
Implementación con principios SOLID y código limpio.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional, Tuple
import json
import os
import logging
from datetime import datetime
from dotenv import load_dotenv
import requests
import uvicorn

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Importar el grafo compilado de LangGraph (sistema simple)
from app.agents.travel_agent import (
    travel_agent_graph,
    invoke_agent,
    resume_after_approval,
    TravelAgentState
)

# Importar sistema multi-agente (5 agentes especializados)
from app.agents.multi_agent_system import (
    invoke_multi_agent_system,
    get_system_status,
    resume_after_human_approval
)

from langchain_core.messages import HumanMessage, AIMessage

# Cargar variables de entorno
load_dotenv()

# Crear aplicación FastAPI
app = FastAPI(
    title="Travel Assistant API",
    description="API para el asistente de viaje con LangGraph",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Modelos Pydantic
class SearchDestinationsRequest(BaseModel):
    query: str
    budget: Optional[str] = None


class GetActivitiesRequest(BaseModel):
    destination: str
    activity_type: Optional[str] = None


class GetDestinationInfoRequest(BaseModel):
    destination: str


class GetTravelRecommendationRequest(BaseModel):
    budget: str
    duration_days: int
    preferences: str


class HumanApprovalRequest(BaseModel):
    action_id: str
    approved: bool
    feedback: Optional[str] = None


class EnrichedTravelRequest(BaseModel):
    """Modelo para recomendaciones personalizadas con contexto completo"""
    # Información básica
    travel_purpose: str  # "relax", "adventure", "culture", "business"
    budget: str  # "bajo", "medio", "alto"
    duration_days: int
    
    # Preferencias personales
    travel_style: str  # "luxury", "budget", "eco", "adventure"
    activity_preferences: List[str]
    climate_preference: str  # "hot", "cold", "mild"
    
    # Información del viajero
    num_travelers: int
    group_type: str  # "solo", "pareja", "familia", "grupo"
    age_group: str  # "18-25", "26-35", "36-50", "50+"
    
    # Restricciones
    dietary_restrictions: Optional[str] = None
    mobility_restrictions: Optional[str] = None
    visa_requirements: Optional[str] = None
    
    # Contexto del usuario (enviado desde frontend)
    user_latitude: Optional[float] = None
    user_longitude: Optional[float] = None
    current_weather: Optional[Dict[str, Any]] = None
    current_time: Optional[str] = None
    current_season: Optional[str] = None


class AgentMessage(BaseModel):
    messages: List[Dict[str, Any]]
    current_destination: Optional[str] = None
    user_preferences: Optional[Dict[str, Any]] = None


# Estado global del agente (simplificado sin LangGraph por ahora)
agent_state = {
    "messages": [],
    "pending_approvals": {},
    "execution_log": []
}


# ==================== FUNCIONES DE CONTEXTO ====================

async def get_weather(latitude: float, longitude: float) -> Dict[str, Any]:
    """
    Obtiene información del clima usando Open-Meteo (gratuito, sin API key).
    
    Args:
        latitude: Latitud de la ubicación
        longitude: Longitud de la ubicación
    
    Returns:
        Diccionario con datos del clima actual
    """
    try:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
            "timezone": "auto"
        }
        response = requests.get(url, params=params, timeout=5)
        data = response.json()
        current = data.get("current", {})
        
        # Mapear códigos de clima a descripciones
        weather_codes = {
            0: "Despejado", 1: "Mayormente despejado", 2: "Parcialmente nublado",
            3: "Nublado", 45: "Neblina", 48: "Niebla",
            51: "Llovizna ligera", 53: "Llovizna moderada", 55: "Llovizna fuerte",
            61: "Lluvia ligera", 63: "Lluvia moderada", 65: "Lluvia fuerte",
            71: "Nevada ligera", 73: "Nevada moderada", 75: "Nevada fuerte",
            95: "Tormenta"
        }
        
        weather_code = current.get("weather_code", 0)
        weather_description = weather_codes.get(weather_code, "Desconocido")
        
        return {
            "temperature": current.get("temperature_2m"),
            "feels_like": current.get("apparent_temperature"),
            "humidity": current.get("relative_humidity_2m"),
            "wind_speed": current.get("wind_speed_10m"),
            "description": weather_description,
            "weather_code": weather_code,
            "timezone": data.get("timezone", "UTC")
        }
    except Exception as e:
        print(f"Error obteniendo clima: {e}")
        return {
            "temperature": None,
            "description": "No disponible",
            "error": str(e)
        }


def get_season_from_month(month: int, latitude: float) -> str:
    """
    Determina la estación según el mes y hemisferio.
    
    Args:
        month: Mes del año (1-12)
        latitude: Latitud para determinar hemisferio
    
    Returns:
        Nombre de la estación
    """
    # Hemisferio norte
    if latitude >= 0:
        if month in [12, 1, 2]:
            return "Invierno"
        elif month in [3, 4, 5]:
            return "Primavera"
        elif month in [6, 7, 8]:
            return "Verano"
        else:
            return "Otoño"
    # Hemisferio sur
    else:
        if month in [12, 1, 2]:
            return "Verano"
        elif month in [3, 4, 5]:
            return "Otoño"
        elif month in [6, 7, 8]:
            return "Invierno"
        else:
            return "Primavera"


# ==================== RUTAS API ====================
@app.get("/health")
async def health_check():
    """Verifica que la API esté funcionando"""
    return {
        "status": "healthy",
        "service": "Travel Assistant API",
        "version": "1.0.0"
    }


@app.post("/api/search-destinations")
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
        # Construir query para el agente
        budget_text = f" con presupuesto {request.budget}" if request.budget else ""
        query = f"Busca destinos de tipo: {request.query}{budget_text}"
        
        # Invocar agente LangGraph
        result = invoke_agent(query)
        
        # Extraer respuesta del agente (el agente devuelve 'result' con el string)
        response_text = result.get("result", "No se encontraron resultados.")
        
        # Registrar en log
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


@app.post("/api/get-activities")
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


@app.post("/api/get-destination-info")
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


@app.post("/api/get-recommendation")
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
        query = f"Recomiéndame destinos para un viaje de {request.duration_days} días con presupuesto {request.budget} y preferencias: {request.preferences}"
        
        result = invoke_agent(query)
        
        # Verificar si requiere aprobación humana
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


@app.post("/api/get-personalized-recommendation")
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
        # Construir prompt enriquecido para el LLM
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
        
        # Invocar agente con contexto enriquecido
        result = invoke_agent(enriched_prompt)
        
        # Verificar si requiere aprobación humana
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
        
        # Registrar en log con contexto completo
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


@app.post("/api/get-user-context")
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
        city = None
        country = None
        timezone = None
        
        # Si no hay coordenadas, intentar obtener por IP
        if latitude is None or longitude is None:
            try:
                response = requests.get("https://ipapi.co/json/", timeout=5)
                data = response.json()
                latitude = data.get("latitude", 40.4168)  # Default: Madrid
                longitude = data.get("longitude", -3.7038)
                city = data.get("city", "Madrid")
                country = data.get("country_name", "España")
                timezone = data.get("timezone", "Europe/Madrid")
            except:
                latitude = 40.4168  # Default: Madrid
                longitude = -3.7038
                city = "Madrid"
                country = "España"
                timezone = "Europe/Madrid"
        else:
            # Geocodificación inversa para obtener ciudad y país
            try:
                geocode_url = f"https://nominatim.openstreetmap.org/reverse?format=json&lat={latitude}&lon={longitude}&accept-language=es"
                headers = {'User-Agent': 'TravelAssistant/1.0'}
                geocode_response = requests.get(geocode_url, headers=headers, timeout=5)
                
                if geocode_response.status_code == 200:
                    geocode_data = geocode_response.json()
                    address = geocode_data.get('address', {})
                    
                    # Obtener ciudad (priorizar city, luego town, luego village)
                    city = (address.get('city') or 
                           address.get('town') or 
                           address.get('village') or 
                           address.get('municipality') or
                           address.get('state') or
                           'Unknown')
                    
                    country = address.get('country', 'Unknown')
                    
                    # Obtener timezone de la respuesta de IP
                    try:
                        ip_response = requests.get("https://ipapi.co/json/", timeout=3)
                        ip_data = ip_response.json()
                        timezone = ip_data.get("timezone", "UTC")
                    except:
                        timezone = "UTC"
                        
            except Exception as geo_error:
                logger.warning(f"Geocoding error: {geo_error}")
                city = "Unknown"
                country = "Unknown"
                timezone = "UTC"
        
        # Obtener clima
        weather = await get_weather(latitude, longitude)
        
        # Obtener hora y estación
        now = datetime.now()
        current_time = now.isoformat()
        month = now.month
        
        # Determinar estación
        season = get_season_from_month(month, latitude)
        
        return {
            "success": True,
            "context": {
                "location": {
                    "latitude": latitude,
                    "longitude": longitude,
                    "city": city,
                    "country": country,
                    "timezone": timezone
                },
                "weather": weather,
                "time": current_time,
                "season": season
            }
        }
    except Exception as e:
        logger.error(f"Error in get_user_context: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== ENDPOINTS DEL SISTEMA MULTI-AGENTE ====================

@app.get("/api/multi-agent/status")
async def multi_agent_status():
    """
    Obtiene el estado del sistema multi-agente.
    
    **Respuesta:**
    - 5 agentes especializados y sus herramientas
    - Estado operativo del sistema
    - Características implementadas (Human-in-the-Loop, LangSmith, etc.)
    """
    try:
        status = get_system_status()
        return {
            "success": True,
            "data": status
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/multi-agent/execute")
async def execute_multi_agent(request: EnrichedTravelRequest):
    """
    Ejecuta el sistema multi-agente completo con los 5 agentes especializados.
    
    **Flujo de Ejecución:**
    1. 🧳 Destination Finder → Encuentra destinos
    2. 🎯 Activity Planner → Planifica actividades
    3. 💰 Budget Optimizer → Optimiza presupuesto
    4. ✅ Approval Manager → Valida y solicita aprobación humana (HUMAN-IN-THE-LOOP)
    5. 📊 Travel Optimizer → Genera recomendación final
    
    **Parámetros:**
    - travel_purpose, budget, duration_days
    - travel_style, activity_preferences, climate_preference
    - num_travelers, group_type, age_group
    - dietary_restrictions, mobility_restrictions, visa_requirements
    - user_latitude, user_longitude, current_weather, current_time, current_season
    
    **Respuesta:**
    - Resultados de cada agente
    - Recomendación final personalizada
    - Estado de aprobación humana si aplica
    """
    try:
        # Construir contexto enriquecido del usuario
        user_context = {
            "location": {
                "latitude": request.user_latitude or 0,
                "longitude": request.user_longitude or 0
            },
            "weather": request.current_weather or {},
            "time": request.current_time or datetime.now().isoformat(),
            "season": request.current_season or "Unknown",
            "preferences": {
                "travel_purpose": request.travel_purpose,
                "budget": request.budget,
                "duration_days": request.duration_days,
                "travel_style": request.travel_style,
                "activity_preferences": request.activity_preferences,
                "climate_preference": request.climate_preference,
                "num_travelers": request.num_travelers,
                "group_type": request.group_type,
                "age_group": request.age_group
            },
            "restrictions": {
                "dietary": request.dietary_restrictions,
                "mobility": request.mobility_restrictions,
                "visa": request.visa_requirements
            }
        }
        
        # Construir query enriquecido para el sistema multi-agente
        weather_info = request.current_weather or {}
        query = f"""
Necesito una recomendación completa de viaje con máximo detalle.

📍 CONTEXTO ACTUAL DEL USUARIO:
- Ubicación: Latitud {request.user_latitude}, Longitud {request.user_longitude}
- Clima actual: {weather_info.get('temperature', 'N/A')}°C - {weather_info.get('description', 'N/A')}
- Estación: {request.current_season}
- Hora local: {request.current_time}

🎯 PREFERENCIAS DE VIAJE:
- Propósito: {request.travel_purpose}
- Presupuesto: {request.budget}
- Duración: {request.duration_days} días
- Estilo: {request.travel_style}
- Actividades favoritas: {', '.join(request.activity_preferences)}
- Clima preferido: {request.climate_preference}

👥 INFORMACIÓN DEL GRUPO:
- Número de viajeros: {request.num_travelers}
- Tipo de grupo: {request.group_type}
- Rango de edad: {request.age_group}

⚠️ RESTRICCIONES Y CONSIDERACIONES:
- Restricciones dietéticas: {request.dietary_restrictions or 'Ninguna'}
- Restricciones de movilidad: {request.mobility_restrictions or 'Ninguna'}
- Requisitos de visa/pasaporte: {request.visa_requirements or 'Ninguno'}

Por favor, coordina los 5 agentes especializados para generar la mejor recomendación posible.
Cada agente debe aportar su expertise:
1. Destination Finder: Encuentra los mejores destinos
2. Activity Planner: Crea un itinerario perfecto
3. Budget Optimizer: Calcula costos y encuentra ofertas
4. Approval Manager: Valida todo (requiere aprobación humana)
5. Travel Optimizer: Combina todo en una recomendación final inspiradora
        """
        
        # Invocar sistema multi-agente
        result = invoke_multi_agent_system(query, user_context)
        
        # Si requiere aprobación humana, guardar en estado global
        if result.get("requires_human_approval"):
            action_id = f"multiagent_{datetime.now().timestamp()}"
            agent_state["pending_approvals"][action_id] = {
                "type": "multi_agent_recommendation",
                "data": result,
                "user_context": user_context,
                "timestamp": datetime.now().isoformat()
            }
            
            return {
                "success": True,
                "requires_approval": True,
                "action_id": action_id,
                "approval_info": result.get("approval_pending", {}),
                "agents_executed": result.get("agents_executed", []),
                "destination_results": result.get("destination_results", {}),
                "activity_results": result.get("activity_results", {}),
                "budget_results": result.get("budget_results", {}),
                "message": "⏸️ Sistema multi-agente completó el análisis. Requiere aprobación humana para continuar."
            }
        
        # Registrar en log de ejecución
        agent_state["execution_log"].append({
            "action": "multi_agent_execution",
            "agents": result.get("agents_executed", []),
            "user_context": user_context,
            "success": result.get("success", False),
            "timestamp": datetime.now().isoformat()
        })
        
        return {
            "success": result.get("success", False),
            "data": {
                "status": "completed",
                "agents_executed": result.get("agents_executed", []),
                "destination_results": result.get("destination_results", {}),
                "activity_results": result.get("activity_results", {}),
                "budget_results": result.get("budget_results", {}),
                "approval_status": result.get("approval_status", {}),
                "final_recommendation": result.get("final_recommendation", {}),
                "recommendation_text": result.get("result", "No se generó recomendación"),
                "context_used": user_context,
                "provider": "langgraph_multi_agent",
                "version": "2.0.0",
                "architecture": "5 Specialized Agents + Supervisor",
                "features": ["Multi-Agent", "Human-in-the-Loop", "LangSmith Tracking"]
            }
        }
        
    except Exception as e:
        import traceback
        error_detail = {
            "error": str(e),
            "traceback": traceback.format_exc(),
            "timestamp": datetime.now().isoformat()
        }
        raise HTTPException(status_code=500, detail=error_detail)


@app.post("/api/multi-agent/approve")
async def approve_multi_agent(request: HumanApprovalRequest):
    """
    Endpoint para aprobar una recomendación del sistema multi-agente.
    Este es el punto de HUMAN-IN-THE-LOOP del sistema.
    
    **Parámetros:**
    - action_id: ID de la recomendación a aprobar
    - approved: Si fue aprobada (true/false)
    - feedback: Retroalimentación opcional del humano
    
    **Respuesta:**
    Resultado final del sistema después de la aprobación
    """
    try:
        # Buscar aprobación pendiente
        pending = agent_state["pending_approvals"].get(request.action_id)
        
        if not pending:
            raise HTTPException(status_code=404, detail="Acción no encontrada")
        
        # Reanudar ejecución con aprobación humana
        result_data = pending.get("data", {})
        
        if not request.approved:
            # Si fue rechazado, registrar y devolver
            agent_state["execution_log"].append({
                "action": "multi_agent_approval",
                "action_id": request.action_id,
                "approved": False,
                "feedback": request.feedback,
                "timestamp": datetime.now().isoformat()
            })
            
            # Limpiar aprobación pendiente
            del agent_state["pending_approvals"][request.action_id]
            
            return {
                "success": False,
                "message": f"❌ Recomendación rechazada. Feedback: {request.feedback or 'N/A'}",
                "approved": False,
                "action_id": request.action_id
            }
        
        # Si fue aprobado, registrar y devolver recomendación final
        agent_state["execution_log"].append({
            "action": "multi_agent_approval",
            "action_id": request.action_id,
            "approved": True,
            "feedback": request.feedback,
            "timestamp": datetime.now().isoformat()
        })
        
        # Limpiar aprobación pendiente
        del agent_state["pending_approvals"][request.action_id]
        
        return {
            "success": True,
            "message": f"✅ Recomendación aprobada. {request.feedback or ''}",
            "approved": True,
            "action_id": request.action_id,
            "final_recommendation": result_data.get("final_recommendation", {}),
            "recommendation_text": result_data.get("result", ""),
            "agents_executed": result_data.get("agents_executed", [])
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/request-approval")
async def request_approval(request: HumanApprovalRequest):
    """
    Endpoint para registrar aprobación humana y reanudar ejecución del agente.
    Este es el punto de human-in-the-loop del sistema.
    
    **Parámetros:**
    - action_id: ID de la acción a aprobar
    - approved: Si fue aprobada (true/false)
    - feedback: Retroalimentación opcional
    
    **Respuesta:**
    Resultado de reanudar la ejecución del agente
    """
    try:
        # Buscar aprobación pendiente
        pending = agent_state["pending_approvals"].get(request.action_id)
        
        if not pending:
            raise HTTPException(status_code=404, detail="Acción no encontrada")
        
        # Reanudar ejecución del agente con la aprobación
        state = {
            "messages": [],
            "current_destination": None,
            "pending_approval": pending,
            "approval_required": True
        }
        
        result = resume_after_approval(
            state,
            request.approved,
            request.feedback
        )
        
        # Limpiar aprobación pendiente
        del agent_state["pending_approvals"][request.action_id]
        
        agent_state["execution_log"].append({
            "action": "human_approval",
            "action_id": request.action_id,
            "approved": request.approved,
            "timestamp": datetime.now().isoformat()
        })
        
        messages = result.get("messages", [])
        last_message = messages[-1] if messages else None
        response_text = last_message.content if last_message else "Proceso completado."
        
        return {
            "success": True,
            "message": f"Aprobación {'aceptada' if request.approved else 'rechazada'} para acción {request.action_id}",
            "approved": request.approved,
            "result": response_text
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/execution-log")
async def get_execution_log():
    """
    Obtiene el log de ejecución del agente.
    Útil para observabilidad y debugging.
    
    **Respuesta:**
    Lista de acciones ejecutadas con detalles
    """
    return {
        "success": True,
        "log_count": len(agent_state["execution_log"]),
        "executions": agent_state["execution_log"]
    }


@app.get("/api/pending-approvals")
async def get_pending_approvals():
    """
    Obtiene las aprobaciones humanas pendientes.
    
    **Respuesta:**
    Lista de acciones pendientes de aprobación
    """
    return {
        "success": True,
        "pending_count": len(agent_state["pending_approvals"]),
        "pending": agent_state["pending_approvals"]
    }


@app.get("/api/available-tools")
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


# Endpoint raíz
@app.get("/")
async def root():
    """Endpoint raíz de la API"""
    return {
        "message": "Welcome to Travel Assistant API",
        "docs": "/docs",
        "health": "/health",
        "llm_config": "/api/llm/config"
    }


@app.get("/api/llm/config")
async def get_llm_config():
    """Obtiene la configuración actual del LLM"""
    from app.config import settings
    from app.services.llm_service import llm_service
    
    return {
        "provider": settings.LLM_PROVIDER,
        "model": llm_service.model,
        "temperature": llm_service.temperature,
        "max_tokens": llm_service.max_tokens,
        "api_key_configured": llm_service.api_key is not None and len(llm_service.api_key) > 0,
        "endpoint": llm_service.endpoints.get(settings.LLM_PROVIDER)
    }


@app.post("/api/llm/test")
async def test_llm():
    """Prueba la conexión con el LLM"""
    from app.services.llm_service import llm_service
    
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


# ==================== STREAMING ENDPOINTS FOR REAL-TIME VISIBILITY ====================

from fastapi.responses import StreamingResponse
import asyncio

@app.post("/api/multi-agent/execute-stream")
async def execute_multi_agent_stream(request: EnrichedTravelRequest):
    """
    Ejecuta el sistema multi-agente con streaming en tiempo real.
    Envía eventos Server-Sent Events (SSE) para monitoreo en vivo.
    
    Este endpoint es ideal para la demostración ya que permite ver
    cada agente ejecutándose en tiempo real en el frontend.
    """
    
    async def generate_events():
        """Genera eventos SSE durante la ejecución"""
        try:
            # Evento inicial
            yield f"data: {json.dumps({'type': 'start', 'message': 'Iniciando sistema multi-agente', 'timestamp': datetime.now().isoformat()})}\n\n"
            await asyncio.sleep(0.5)
            
            # Preparar contexto del usuario
            user_context = request.dict()
            query = f"Necesito planificar un viaje de {request.duration_days} días con presupuesto {request.budget} para {request.travel_purpose}"
            
            # Simular ejecución paso a paso (en producción, esto sería streaming real del grafo)
            agents = [
                {"name": "Destination Finder", "icon": "🧳", "description": "Buscando destinos perfectos..."},
                {"name": "Activity Planner", "icon": "🎯", "description": "Planificando actividades..."},
                {"name": "Budget Optimizer", "icon": "💰", "description": "Optimizando presupuesto..."},
                {"name": "Approval Manager", "icon": "✅", "description": "Solicitando aprobación humana..."},
            ]
            
            # Enviar progreso de cada agente
            for i, agent in enumerate(agents):
                yield f"data: {json.dumps({'type': 'agent_start', 'agent': agent, 'step': i+1, 'total': 5, 'timestamp': datetime.now().isoformat()})}\n\n"
                await asyncio.sleep(2)  # Simular procesamiento
                
                yield f"data: {json.dumps({'type': 'agent_complete', 'agent': agent, 'step': i+1, 'timestamp': datetime.now().isoformat()})}\n\n"
                await asyncio.sleep(0.5)
            
            # Ejecutar el sistema completo
            result = invoke_multi_agent_system(query, user_context)
            
            # Verificar si requiere aprobación
            if result.get("requires_human_approval"):
                yield f"data: {json.dumps({'type': 'human_approval_required', 'action_id': result.get('action_id', 'unknown'), 'approval_info': result.get('approval_info', {}), 'timestamp': datetime.now().isoformat()})}\n\n"
            else:
                # Último agente
                yield f"data: {json.dumps({'type': 'agent_start', 'agent': {'name': 'Travel Optimizer', 'icon': '📊', 'description': 'Generando recomendación final...'}, 'step': 5, 'total': 5, 'timestamp': datetime.now().isoformat()})}\n\n"
                await asyncio.sleep(2)
                
                yield f"data: {json.dumps({'type': 'complete', 'result': result, 'timestamp': datetime.now().isoformat()})}\n\n"
            
        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'error': str(e), 'timestamp': datetime.now().isoformat()})}\n\n"
    
    return StreamingResponse(
        generate_events(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"  # Disable buffering for nginx
        }
    )


@app.get("/api/graph/visualization")
async def get_graph_visualization():
    """
    Retorna la estructura del grafo LangGraph para visualización.
    Útil para generar diagramas en el frontend.
    """
    return {
        "success": True,
        "graph": {
            "nodes": [
                {
                    "id": "destination_finder",
                    "name": "Destination Finder",
                    "icon": "🧳",
                    "type": "agent",
                    "tools": ["search_destinations", "analyze_climate", "calculate_distance"],
                    "next": ["activity_planner"]
                },
                {
                    "id": "activity_planner",
                    "name": "Activity Planner",
                    "icon": "🎯",
                    "type": "agent",
                    "tools": ["get_activities", "optimize_schedule"],
                    "next": ["budget_optimizer"]
                },
                {
                    "id": "budget_optimizer",
                    "name": "Budget Optimizer",
                    "icon": "💰",
                    "type": "agent",
                    "tools": ["calculate_budget", "find_deals"],
                    "next": ["approval_manager"]
                },
                {
                    "id": "approval_manager",
                    "name": "Approval Manager",
                    "icon": "✅",
                    "type": "agent",
                    "tools": ["validate_recommendation", "request_human_approval"],
                    "isHumanInLoop": True,
                    "next": ["travel_optimizer"]
                },
                {
                    "id": "travel_optimizer",
                    "name": "Travel Optimizer",
                    "icon": "📊",
                    "type": "agent",
                    "tools": ["combine_data", "generate_final_recommendation"],
                    "next": []
                }
            ],
            "edges": [
                {"from": "destination_finder", "to": "activity_planner", "type": "sequential"},
                {"from": "activity_planner", "to": "budget_optimizer", "type": "sequential"},
                {"from": "budget_optimizer", "to": "approval_manager", "type": "sequential"},
                {"from": "approval_manager", "to": "travel_optimizer", "type": "conditional"},
            ],
            "metadata": {
                "type": "StateGraph",
                "total_agents": 5,
                "total_tools": 15,
                "has_human_in_loop": True,
                "langsmith_enabled": True
            }
        }
    }


@app.post("/api/chat")
async def chat_endpoint(request: dict):
    """
    Natural conversation endpoint for AI chat.
    Processes user queries in natural language and provides intelligent responses.
    Uses fallback system when OpenAI is unavailable.
    Accepts optional user_context with form data for more personalized responses.
    """
    try:
        user_message = request.get("message", "")
        location = request.get("location", {})
        conversation_history = request.get("conversation_history", [])
        additional_context = request.get("user_context", {})  # Form data from frontend
        use_multi_agent = request.get("use_multi_agent", False)  # NEW: Flag to use multi-agent system
        
        if not user_message:
            return {"success": False, "error": "Message is required"}
        
        # Build user context from location and form data
        user_context = {
            "latitude": location.get("latitude"),
            "longitude": location.get("longitude"),
            "city": location.get("city", "Unknown"),
            "country": location.get("country", "Unknown"),
            "timezone": location.get("timezone"),
            "conversation_history": conversation_history,
            # Add form preferences if provided
            "travel_purpose": additional_context.get("travel_purpose"),
            "budget": additional_context.get("budget"),
            "duration_days": additional_context.get("duration_days"),
            "travel_style": additional_context.get("travel_style"),
            "activity_preferences": additional_context.get("activity_preferences", []),
            "climate_preference": additional_context.get("climate_preference"),
            "num_travelers": additional_context.get("num_travelers"),
            "group_type": additional_context.get("group_type"),
            "age_group": additional_context.get("age_group"),
            "dietary_restrictions": additional_context.get("dietary_restrictions"),
            "mobility_restrictions": additional_context.get("mobility_restrictions")
        }
        
        # Decide which agent system to use
        result = None
        fallback_used = False
        
        try:
            if use_multi_agent:
                # Use Multi-Agent System (5 agents) for complex planning
                logger.info("Using Multi-Agent System for complex planning")
                try:
                    result = invoke_multi_agent_system(user_message, user_context)
                    
                    if not result.get("success"):
                        logger.warning("Multi-agent system failed, falling back to conversational agent")
                        from app.agents.conversational_agent import chat_with_travel_agent
                        result = chat_with_travel_agent(user_message, user_context)
                        
                except Exception as e:
                    logger.error(f"Error in multi-agent system: {str(e)}, using conversational agent")
                    from app.agents.conversational_agent import chat_with_travel_agent
                    result = chat_with_travel_agent(user_message, user_context)
            else:
                # Use lightweight conversational agent for simple queries
                logger.info("Using Conversational Agent for simple query")
                from app.agents.conversational_agent import chat_with_travel_agent
                result = chat_with_travel_agent(user_message, user_context)
            
            # If both fail, use fallback
            if not result.get("success") or not result.get("response"):
                logger.warning("Agent failed, using fallback system")
                from app.agents.fallback_agent import get_fallback_response
                result = get_fallback_response(user_message, user_context)
                fallback_used = True
                
        except Exception as e:
            logger.error(f"Critical error in chat system: {str(e)}, using fallback")
            from app.agents.fallback_agent import get_fallback_response
            result = get_fallback_response(user_message, user_context)
            fallback_used = True
        
        # Extract and format the response
        response_text = ""
        if result.get("success"):
            # For conversational agent, response is directly available
            response_text = result.get("response", "")
            if not response_text:
                # Fallback for multi-agent system format
                final_rec = result.get("final_recommendation", {})
                response_text = final_rec.get("response", result.get("result", "I can help you with travel planning!"))
        else:
            response_text = "I'm having trouble processing your request right now. Please try again in a moment."
        
        return {
            "success": True,
            "response": response_text,
            "agents_used": result.get("agents_executed", ["Conversational Travel Agent"]),
            "requires_approval": result.get("requires_human_approval", False),
            "context": user_context,
            "timestamp": datetime.now().isoformat(),
            "fallback_mode": fallback_used
        }
        
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}")
        # Last resort fallback
        try:
            from app.agents.fallback_agent import get_fallback_response
            result = get_fallback_response(request.get("message", ""), {
                "city": request.get("location", {}).get("city", "your city"),
                "country": request.get("location", {}).get("country", "your country")
            })
            return {
                "success": True,
                "response": result.get("result", "I can help you with travel planning!"),
                "agents_used": result.get("agents_executed", []),
                "requires_approval": False,
                "context": user_context if 'user_context' in locals() else {},
                "timestamp": datetime.now().isoformat(),
                "fallback_mode": True,
                "error_recovered": True
            }
        except:
            return {
                "success": False,
                "error": str(e),
                "response": "I encountered an error processing your message. Please try again."
            }


@app.post("/api/feedback")
async def submit_feedback(request: dict):
    """
    Human-in-the-Loop: Endpoint to receive user feedback on conversation quality.
    This helps improve the system and track user satisfaction.
    """
    try:
        rating = request.get("rating")
        message_count = request.get("message_count", 0)
        conversation_id = request.get("conversation_id")
        feedback_text = request.get("feedback_text", "")
        user_location = request.get("location", {})
        
        if rating is None:
            return {"success": False, "error": "Rating is required"}
        
        # Log feedback for analysis (in production, save to database)
        feedback_data = {
            "rating": rating,
            "message_count": message_count,
            "conversation_id": conversation_id,
            "feedback_text": feedback_text,
            "location": user_location,
            "timestamp": datetime.now().isoformat()
        }
        
        logger.info(f"User feedback received: {feedback_data}")
        
        # In production: Save to database for analytics
        # db.save_feedback(feedback_data)
        
        return {
            "success": True,
            "message": "Thank you for your feedback!",
            "feedback_processed": True,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error processing feedback: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }


@app.post("/api/confirm-destination")
async def confirm_destination(request: dict):
    """
    Human-in-the-Loop: Endpoint when user confirms they want detailed planning for a destination.
    Triggers the Multi-Agent System for comprehensive travel planning.
    """
    try:
        destination = request.get("destination")
        user_context = request.get("user_context", {})
        
        if not destination:
            return {"success": False, "error": "Destination is required"}
        
        logger.info(f"User confirmed destination: {destination}")
        
        # Build query for multi-agent system
        planning_query = f"""Create a comprehensive travel plan for {destination} with the following:
        
1. Detailed day-by-day itinerary
2. Must-visit attractions and activities
3. Estimated budget breakdown
4. Accommodation recommendations
5. Local dining suggestions
6. Transportation tips
7. Best time to visit
8. Cultural considerations and tips

User context: {user_context.get('city', 'Unknown')} to {destination}
Budget: {user_context.get('budget', 'Medium')}
Duration: {user_context.get('duration_days', '5')} days
Travelers: {user_context.get('num_travelers', '1')}"""

        # Use Multi-Agent System for detailed planning
        result = invoke_multi_agent_system(planning_query, user_context)
        
        if result.get("success"):
            return {
                "success": True,
                "comprehensive_plan": result.get("result"),
                "agents_used": result.get("agents_executed", []),
                "requires_human_approval": result.get("requires_human_approval", False),
                "timestamp": datetime.now().isoformat()
            }
        else:
            return {
                "success": False,
                "error": "Failed to generate comprehensive plan"
            }
            
    except Exception as e:
        logger.error(f"Error in destination confirmation: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
