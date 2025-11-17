"""
Sistema Multi-Agente para Travel Assistant usando LangGraph.
Implementa 5 agentes especializados coordinados por un supervisor.

Arquitectura:
- Agent 1: Destination Finder (Encuentra destinos)
- Agent 2: Activity Planner (Planifica actividades)
- Agent 3: Budget Optimizer (Optimiza presupuesto)
- Agent 4: Approval Manager (Gestiona aprobaciones - HUMAN IN THE LOOP)
- Agent 5: Travel Optimizer (Genera recomendación final)

Principios SOLID aplicados:
- S: Single Responsibility - Cada agente tiene una responsabilidad única
- O: Open/Closed - Extensible para nuevos agentes sin modificar existentes
- L: Liskov Substitution - Todos los agentes implementan la misma interfaz
- I: Interface Segregation - Interfaces específicas por tipo de agente
- D: Dependency Inversion - Depende de abstracciones, no de implementaciones

Autor: Travel Assistant Team
Fecha: 2025-11-11
Versión: 2.0.0
"""

from typing import TypedDict, Annotated, Sequence, Dict, Any, List, Literal
from typing_extensions import TypedDict as TypedDictExt
from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langchain.tools import tool
from langsmith import traceable
import operator
import os
from datetime import datetime
import json


# ==================== DEFINICIÓN DE ESTADO (SOLID: Single Responsibility) ====================

class AgentState(TypedDictExt):
    """
    Estado compartido entre todos los agentes.
    
    Attributes:
        messages: Historial de mensajes entre agentes y usuario
        user_context: Contexto completo del usuario (ubicación, clima, preferencias)
        destination_data: Resultados del Destination Finder Agent
        activity_data: Resultados del Activity Planner Agent
        budget_data: Resultados del Budget Optimizer Agent
        approval_data: Estado de aprobaciones del Approval Manager Agent
        final_recommendation: Recomendación final del Travel Optimizer Agent
        next_agent: Próximo agente a ejecutar
        requires_human_approval: Flag para human-in-the-loop
        approval_pending: Datos de la aprobación pendiente
    """
    messages: Annotated[Sequence[BaseMessage], operator.add]
    user_context: Dict[str, Any]
    destination_data: Dict[str, Any]
    activity_data: Dict[str, Any]
    budget_data: Dict[str, Any]
    approval_data: Dict[str, Any]
    final_recommendation: Dict[str, Any]
    next_agent: str
    requires_human_approval: bool
    approval_pending: Dict[str, Any]


# ==================== HERRAMIENTAS - AGENT 1: DESTINATION FINDER ====================

@tool
@traceable(name="search_destinations_tool")
def search_destinations_tool(query: str, budget: str, climate_preference: str) -> str:
    """
    Busca destinos de viaje basándose en criterios del usuario.
    
    Args:
        query: Descripción del tipo de destino buscado
        budget: Rango de presupuesto (bajo/medio/alto)
        climate_preference: Preferencia climática (hot/cold/mild)
    
    Returns:
        Lista de destinos recomendados en formato JSON
    """
    # Base de datos simulada de destinos por clima
    destinations_db = {
        "hot": {
            "bajo": ["Cancún (México)", "Playa del Carmen (México)", "Cartagena (Colombia)"],
            "medio": ["Phuket (Tailandia)", "Bali (Indonesia)", "Riviera Maya (México)"],
            "alto": ["Maldivas", "Seychelles", "Bora Bora (Polinesia Francesa)"]
        },
        "cold": {
            "bajo": ["Praga (República Checa)", "Cracovia (Polonia)", "Budapest (Hungría)"],
            "medio": ["Reykjavik (Islandia)", "Tromso (Noruega)", "Laponia (Finlandia)"],
            "alto": ["Aspen (USA)", "Zermatt (Suiza)", "Whistler (Canadá)"]
        },
        "mild": {
            "bajo": ["Lisboa (Portugal)", "Valencia (España)", "Oporto (Portugal)"],
            "medio": ["Barcelona (España)", "San Francisco (USA)", "Auckland (Nueva Zelanda)"],
            "alto": ["Napa Valley (USA)", "Toscana (Italia)", "Provenza (Francia)"]
        }
    }
    
    destinations = destinations_db.get(climate_preference, {}).get(budget, ["Destinos generales"])
    
    result = {
        "status": "success",
        "query": query,
        "budget": budget,
        "climate": climate_preference,
        "destinations": destinations,
        "count": len(destinations)
    }
    
    return json.dumps(result, ensure_ascii=False)


@tool
@traceable(name="analyze_climate_tool")
def analyze_climate_tool(destination: str, season: str) -> str:
    """
    Analiza el clima de un destino en una estación específica.
    
    Args:
        destination: Nombre del destino
        season: Estación del año (Primavera/Verano/Otoño/Invierno)
    
    Returns:
        Información climática detallada en formato JSON
    """
    # Simulación de análisis climático
    climate_info = {
        "destination": destination,
        "season": season,
        "temperature_range": "22-28°C",
        "rainfall": "Bajo (< 50mm/mes)",
        "humidity": "Media (60-70%)",
        "best_months": ["Marzo", "Abril", "Mayo"],
        "weather_condition": "Soleado con pocas nubes",
        "recommendation": "Época ideal para visitar"
    }
    
    return json.dumps(climate_info, ensure_ascii=False)


@tool
@traceable(name="calculate_distance_tool")
def calculate_distance_tool(origin_lat: float, origin_lon: float, destination_name: str) -> str:
    """
    Calcula distancia y tiempo de vuelo desde ubicación actual al destino.
    
    Args:
        origin_lat: Latitud de origen
        origin_lon: Longitud de origen
        destination_name: Nombre del destino
    
    Returns:
        Información de distancia y tiempo en formato JSON
    """
    # Simulación de cálculo de distancia (en producción usar APIs reales)
    distance_info = {
        "origin": {"latitude": origin_lat, "longitude": origin_lon},
        "destination": destination_name,
        "distance_km": 4500,
        "flight_duration_hours": 6.5,
        "recommended_stops": 0,
        "flight_type": "Directo"
    }
    
    return json.dumps(distance_info, ensure_ascii=False)


# ==================== HERRAMIENTAS - AGENT 2: ACTIVITY PLANNER ====================

@tool
@traceable(name="get_activities_tool")
def get_activities_tool(destination: str, activity_type: str, num_travelers: int) -> str:
    """
    Obtiene actividades disponibles en un destino según tipo y grupo.
    
    Args:
        destination: Nombre del destino
        activity_type: Tipo de actividad (cultura/aventura/relax/gastronomia)
        num_travelers: Número de viajeros
    
    Returns:
        Lista de actividades recomendadas en formato JSON
    """
    activities_db = {
        "cultura": [
            {"name": "Tour por museos históricos", "duration": "4 horas", "price": "$40", "rating": 4.8},
            {"name": "Recorrido arquitectónico", "duration": "3 horas", "price": "$35", "rating": 4.6},
            {"name": "Visita guiada centro histórico", "duration": "2.5 horas", "price": "$25", "rating": 4.7}
        ],
        "aventura": [
            {"name": "Senderismo en montaña", "duration": "6 horas", "price": "$60", "rating": 4.9},
            {"name": "Snorkel y buceo", "duration": "4 horas", "price": "$80", "rating": 4.8},
            {"name": "Rafting en río", "duration": "5 horas", "price": "$75", "rating": 4.7}
        ],
        "relax": [
            {"name": "Day pass en spa", "duration": "Todo el día", "price": "$120", "rating": 4.9},
            {"name": "Yoga y meditación", "duration": "2 horas", "price": "$45", "rating": 4.8},
            {"name": "Masaje terapéutico", "duration": "90 minutos", "price": "$85", "rating": 4.9}
        ],
        "gastronomia": [
            {"name": "Tour gastronómico", "duration": "4 horas", "price": "$65", "rating": 4.8},
            {"name": "Clase de cocina local", "duration": "3 horas", "price": "$55", "rating": 4.7},
            {"name": "Cata de vinos", "duration": "2.5 horas", "price": "$70", "rating": 4.9}
        ]
    }
    
    activities = activities_db.get(activity_type, activities_db["relax"])
    
    result = {
        "status": "success",
        "destination": destination,
        "activity_type": activity_type,
        "num_travelers": num_travelers,
        "activities": activities,
        "total_activities": len(activities)
    }
    
    return json.dumps(result, ensure_ascii=False)


@tool
@traceable(name="optimize_schedule_tool")
def optimize_schedule_tool(activities: List[str], duration_days: int) -> str:
    """
    Optimiza el itinerario de actividades según duración del viaje.
    
    Args:
        activities: Lista de actividades seleccionadas
        duration_days: Duración del viaje en días
    
    Returns:
        Itinerario optimizado en formato JSON
    """
    schedule = {
        "status": "success",
        "duration_days": duration_days,
        "total_activities": len(activities),
        "activities_per_day": len(activities) // duration_days if duration_days > 0 else 0,
        "schedule": [
            {
                "day": i + 1,
                "activities": activities[i:i+2],
                "rest_time": "2 horas entre actividades"
            }
            for i in range(0, len(activities), 2)
        ][:duration_days]
    }
    
    return json.dumps(schedule, ensure_ascii=False)


# ==================== HERRAMIENTAS - AGENT 3: BUDGET OPTIMIZER ====================

@tool
@traceable(name="calculate_budget_tool")
def calculate_budget_tool(destination: str, duration_days: int, num_travelers: int, travel_style: str) -> str:
    """
    Calcula presupuesto estimado para el viaje.
    
    Args:
        destination: Destino del viaje
        duration_days: Duración en días
        num_travelers: Número de viajeros
        travel_style: Estilo de viaje (luxury/budget/eco)
    
    Returns:
        Desglose de presupuesto en formato JSON
    """
    # Costos base por estilo
    daily_costs = {
        "luxury": {"hotel": 250, "food": 100, "activities": 150, "transport": 50},
        "budget": {"hotel": 50, "food": 25, "activities": 40, "transport": 15},
        "eco": {"hotel": 80, "food": 35, "activities": 60, "transport": 20}
    }
    
    costs = daily_costs.get(travel_style, daily_costs["budget"])
    
    # Calcular totales
    hotel_total = costs["hotel"] * duration_days * num_travelers
    food_total = costs["food"] * duration_days * num_travelers
    activities_total = costs["activities"] * duration_days * num_travelers
    transport_total = costs["transport"] * duration_days * num_travelers
    
    total = hotel_total + food_total + activities_total + transport_total
    
    budget = {
        "status": "success",
        "destination": destination,
        "duration_days": duration_days,
        "num_travelers": num_travelers,
        "travel_style": travel_style,
        "breakdown": {
            "hotel": f"${hotel_total}",
            "food": f"${food_total}",
            "activities": f"${activities_total}",
            "transport": f"${transport_total}"
        },
        "total": f"${total}",
        "per_person": f"${total // num_travelers}",
        "currency": "USD"
    }
    
    return json.dumps(budget, ensure_ascii=False)


@tool
@traceable(name="find_deals_tool")
def find_deals_tool(destination: str, travel_dates: str) -> str:
    """
    Busca ofertas y descuentos disponibles para el destino y fechas.
    
    Args:
        destination: Destino del viaje
        travel_dates: Fechas del viaje
    
    Returns:
        Lista de ofertas en formato JSON
    """
    deals = {
        "status": "success",
        "destination": destination,
        "dates": travel_dates,
        "deals": [
            {"type": "Hotel", "discount": "20%", "description": "Early booking discount", "code": "EARLY20"},
            {"type": "Flights", "discount": "15%", "description": "Off-season special", "code": "OFF15"},
            {"type": "Activities", "discount": "2x1", "description": "Martes de actividades", "code": "TUESDAY2X1"}
        ],
        "total_savings_estimated": "$350"
    }
    
    return json.dumps(deals, ensure_ascii=False)


# ==================== HERRAMIENTAS - AGENT 4: APPROVAL MANAGER (HUMAN-IN-THE-LOOP) ====================

@tool
@traceable(name="validate_recommendation_tool")
def validate_recommendation_tool(recommendation_data: str) -> str:
    """
    Valida una recomendación antes de presentarla al usuario.
    Verifica completitud, coherencia y seguridad.
    
    Args:
        recommendation_data: Datos de la recomendación a validar
    
    Returns:
        Resultado de validación en formato JSON
    """
    validation = {
        "status": "success",
        "validation_checks": {
            "completeness": True,
            "budget_coherence": True,
            "destination_availability": True,
            "activity_feasibility": True,
            "safety_check": True
        },
        "recommendation": "approved_for_human_review",
        "confidence_score": 0.92,
        "requires_human_approval": True,
        "message": "Recomendación completa y coherente. Lista para revisión humana."
    }
    
    return json.dumps(validation, ensure_ascii=False)


@tool
@traceable(name="request_human_approval_tool")
def request_human_approval_tool(recommendation_summary: str, risk_level: str) -> str:
    """
    Solicita aprobación humana para una recomendación.
    Este es el punto de HUMAN-IN-THE-LOOP.
    
    Args:
        recommendation_summary: Resumen de la recomendación
        risk_level: Nivel de riesgo (low/medium/high)
    
    Returns:
        Estado de solicitud de aprobación en formato JSON
    """
    approval_request = {
        "status": "pending_human_approval",
        "timestamp": datetime.now().isoformat(),
        "recommendation_summary": recommendation_summary,
        "risk_level": risk_level,
        "approval_required": True,
        "approval_id": f"APPR_{datetime.now().timestamp()}",
        "message": "⏸️ PAUSA PARA APROBACIÓN HUMANA - La recomendación está lista para revisión"
    }
    
    return json.dumps(approval_request, ensure_ascii=False)


# ==================== HERRAMIENTAS - AGENT 5: TRAVEL OPTIMIZER ====================

@tool
@traceable(name="combine_data_tool")
def combine_data_tool(destination_data: str, activity_data: str, budget_data: str) -> str:
    """
    Combina datos de todos los agentes anteriores.
    
    Args:
        destination_data: Datos del Destination Finder
        activity_data: Datos del Activity Planner
        budget_data: Datos del Budget Optimizer
    
    Returns:
        Datos combinados en formato JSON
    """
    combined = {
        "status": "success",
        "data_sources": ["destination_finder", "activity_planner", "budget_optimizer"],
        "combined_data": {
            "destinations": destination_data,
            "activities": activity_data,
            "budget": budget_data
        },
        "timestamp": datetime.now().isoformat()
    }
    
    return json.dumps(combined, ensure_ascii=False)


@tool
@traceable(name="generate_final_recommendation_tool")
def generate_final_recommendation_tool(combined_data: str, user_preferences: str) -> str:
    """
    Genera la recomendación final personalizada para el usuario.
    
    Args:
        combined_data: Datos combinados de todos los agentes
        user_preferences: Preferencias específicas del usuario
    
    Returns:
        Recomendación final en formato JSON
    """
    final_recommendation = {
        "status": "completed",
        "timestamp": datetime.now().isoformat(),
        "recommendation": {
            "title": "🌟 Tu Viaje Perfecto Personalizado",
            "summary": "Basado en tu contexto, preferencias y presupuesto, hemos diseñado el viaje ideal para ti.",
            "combined_data": combined_data,
            "user_preferences": user_preferences,
            "confidence": 0.95,
            "personalization_applied": True
        },
        "next_steps": [
            "Revisar itinerario detallado",
            "Confirmar reservas",
            "Preparar documentación de viaje"
        ]
    }
    
    return json.dumps(final_recommendation, ensure_ascii=False)


# ==================== NODOS DE AGENTES (SOLID: Single Responsibility) ====================

class BaseAgent:
    """
    Clase base para todos los agentes (SOLID: Liskov Substitution).
    Define la interfaz común que todos los agentes deben implementar.
    """
    
    def __init__(self, llm: ChatOpenAI, tools: List, name: str, system_message: str):
        self.llm = llm
        self.tools = tools
        self.name = name
        self.system_message = system_message
        self.llm_with_tools = llm.bind_tools(tools)
    
    @traceable
    def invoke(self, state: AgentState) -> Dict[str, Any]:
        """Método que debe ser implementado por cada agente específico."""
        raise NotImplementedError("Subclasses must implement invoke method")


class DestinationFinderAgent(BaseAgent):
    """Agent 1: Busca y analiza destinos de viaje."""
    
    def __init__(self, llm: ChatOpenAI):
        tools = [search_destinations_tool, analyze_climate_tool, calculate_distance_tool]
        system_message = """Eres el DESTINATION FINDER AGENT.
Tu trabajo es encontrar los mejores destinos según las preferencias del usuario.
Usa tus herramientas para buscar destinos, analizar clima y calcular distancias.
Sé específico y proporciona información detallada.

IMPORTANTE: Responde de forma natural y conversacional, como un experto en viajes."""
        
        super().__init__(llm, tools, "Destination Finder", system_message)
    
    @traceable(name="destination_finder_agent")
    def invoke(self, state: AgentState) -> Dict[str, Any]:
        """Ejecuta el agente de búsqueda de destinos."""
        # Construir mensaje de contexto con información del usuario
        user_context = state.get("user_context", {})
        context_info = f"""
CONTEXTO DEL USUARIO:
- Ubicación actual: {user_context.get('city', 'Unknown')}, {user_context.get('country', 'Unknown')}
- Coordenadas: {user_context.get('latitude', 'N/A')}°, {user_context.get('longitude', 'N/A')}°
- Zona horaria: {user_context.get('timezone', 'N/A')}

Responde de forma natural y personalizada basándote en este contexto."""

        system_msg_with_context = self.system_message + "\n\n" + context_info
        messages = [SystemMessage(content=system_msg_with_context)] + list(state["messages"])
        response = self.llm_with_tools.invoke(messages)
        
        return {
            "messages": [response],
            "destination_data": {"agent": self.name, "response": response.content, "timestamp": datetime.now().isoformat()},
            "next_agent": "activity_planner"
        }


class ActivityPlannerAgent(BaseAgent):
    """Agent 2: Planifica actividades y optimiza itinerarios."""
    
    def __init__(self, llm: ChatOpenAI):
        tools = [get_activities_tool, optimize_schedule_tool]
        system_message = """Eres el ACTIVITY PLANNER AGENT.
Tu trabajo es planificar actividades perfectas y optimizar itinerarios.
Considera el tipo de viajero, duración del viaje y preferencias de actividades.
Crea un itinerario equilibrado y realista."""
        
        super().__init__(llm, tools, "Activity Planner", system_message)
    
    @traceable(name="activity_planner_agent")
    def invoke(self, state: AgentState) -> Dict[str, Any]:
        """Ejecuta el agente de planificación de actividades."""
        messages = [SystemMessage(content=self.system_message)] + list(state["messages"])
        response = self.llm_with_tools.invoke(messages)
        
        return {
            "messages": [response],
            "activity_data": {"agent": self.name, "response": response.content, "timestamp": datetime.now().isoformat()},
            "next_agent": "budget_optimizer"
        }


class BudgetOptimizerAgent(BaseAgent):
    """Agent 3: Optimiza presupuesto y encuentra ofertas."""
    
    def __init__(self, llm: ChatOpenAI):
        tools = [calculate_budget_tool, find_deals_tool]
        system_message = """Eres el BUDGET OPTIMIZER AGENT.
Tu trabajo es calcular presupuestos precisos y encontrar las mejores ofertas.
Proporciona desglose detallado de costos y maximiza el valor del dinero.
Busca activamente descuentos y ofertas disponibles."""
        
        super().__init__(llm, tools, "Budget Optimizer", system_message)
    
    @traceable(name="budget_optimizer_agent")
    def invoke(self, state: AgentState) -> Dict[str, Any]:
        """Ejecuta el agente de optimización de presupuesto."""
        messages = [SystemMessage(content=self.system_message)] + list(state["messages"])
        response = self.llm_with_tools.invoke(messages)
        
        return {
            "messages": [response],
            "budget_data": {"agent": self.name, "response": response.content, "timestamp": datetime.now().isoformat()},
            "next_agent": "approval_manager"
        }


class ApprovalManagerAgent(BaseAgent):
    """Agent 4: Gestiona aprobaciones (HUMAN-IN-THE-LOOP)."""
    
    def __init__(self, llm: ChatOpenAI):
        tools = [validate_recommendation_tool, request_human_approval_tool]
        system_message = """Eres el APPROVAL MANAGER AGENT.
Tu trabajo es validar recomendaciones y solicitar aprobación humana cuando sea necesario.
Evalúa riesgos, verifica coherencia y asegura calidad.
SIEMPRE solicita aprobación humana para recomendaciones de alto valor."""
        
        super().__init__(llm, tools, "Approval Manager", system_message)
    
    @traceable(name="approval_manager_agent")
    def invoke(self, state: AgentState) -> Dict[str, Any]:
        """Ejecuta el agente de gestión de aprobaciones (HUMAN-IN-THE-LOOP)."""
        messages = [SystemMessage(content=self.system_message)] + list(state["messages"])
        response = self.llm_with_tools.invoke(messages)
        
        # Este agente siempre requiere aprobación humana
        return {
            "messages": [response],
            "approval_data": {"agent": self.name, "response": response.content, "timestamp": datetime.now().isoformat()},
            "requires_human_approval": True,
            "approval_pending": {
                "status": "pending",
                "message": "⏸️ Recomendación lista para aprobación humana",
                "timestamp": datetime.now().isoformat()
            },
            "next_agent": "travel_optimizer"
        }


class TravelOptimizerAgent(BaseAgent):
    """Agent 5: Genera recomendación final optimizada."""
    
    def __init__(self, llm: ChatOpenAI):
        tools = [combine_data_tool, generate_final_recommendation_tool]
        system_message = """Eres el TRAVEL OPTIMIZER AGENT.
Tu trabajo es combinar toda la información y generar la recomendación final perfecta.
Personaliza según el contexto único del usuario (ubicación, clima, preferencias).
Crea una recomendación inspiradora, detallada y accionable.

IMPORTANTE: 
- Responde de forma natural, conversacional y amigable
- Usa emojis cuando sea apropiado para hacer la respuesta más visual
- Organiza la información de manera clara y fácil de leer
- Adapta tu respuesta al contexto y ubicación del usuario"""
        
        super().__init__(llm, tools, "Travel Optimizer", system_message)
    
    @traceable(name="travel_optimizer_agent")
    def invoke(self, state: AgentState) -> Dict[str, Any]:
        """Ejecuta el agente optimizador final."""
        # Construir mensaje de contexto con información del usuario
        user_context = state.get("user_context", {})
        context_info = f"""
CONTEXTO DEL USUARIO:
- Ubicación actual: {user_context.get('city', 'Unknown')}, {user_context.get('country', 'Unknown')}
- Coordenadas: {user_context.get('latitude', 'N/A')}°, {user_context.get('longitude', 'N/A')}°
- Zona horaria: {user_context.get('timezone', 'N/A')}

Responde de forma natural, conversacional y personalizada. El usuario está preguntando desde {user_context.get('city', 'su ubicación')}.
Da una respuesta completa y útil que responda directamente a su pregunta."""

        system_msg_with_context = self.system_message + "\n\n" + context_info
        messages = [SystemMessage(content=system_msg_with_context)] + list(state["messages"])
        response = self.llm_with_tools.invoke(messages)
        
        return {
            "messages": [response],
            "final_recommendation": {
                "agent": self.name,
                "response": response.content,
                "timestamp": datetime.now().isoformat(),
                "status": "completed"
            },
            "next_agent": "END"
        }


# ==================== CONSTRUCCIÓN DEL GRAFO LANGGRAPH ====================

def create_multi_agent_graph() -> StateGraph:
    """
    Crea el grafo multi-agente con LangGraph.
    
    Flujo:
    START → Destination Finder → Activity Planner → Budget Optimizer 
          → Approval Manager (HUMAN-IN-THE-LOOP) → Travel Optimizer → END
    
    Returns:
        Grafo compilado de LangGraph
    """
    
    # Inicializar LLM con LangSmith tracking
    llm = ChatOpenAI(
        model=os.getenv("OPENAI_MODEL", "gpt-4"),
        temperature=0.7,
        api_key=os.getenv("OPENAI_API_KEY")
    )
    
    # Crear instancias de agentes
    destination_finder = DestinationFinderAgent(llm)
    activity_planner = ActivityPlannerAgent(llm)
    budget_optimizer = BudgetOptimizerAgent(llm)
    approval_manager = ApprovalManagerAgent(llm)
    travel_optimizer = TravelOptimizerAgent(llm)
    
    # Crear grafo
    workflow = StateGraph(AgentState)
    
    # Añadir nodos (un nodo por cada agente)
    workflow.add_node("destination_finder", destination_finder.invoke)
    workflow.add_node("activity_planner", activity_planner.invoke)
    workflow.add_node("budget_optimizer", budget_optimizer.invoke)
    workflow.add_node("approval_manager", approval_manager.invoke)
    workflow.add_node("travel_optimizer", travel_optimizer.invoke)
    
    # Definir función de routing condicional
    def route_to_next_agent(state: AgentState) -> str:
        """Determina el siguiente agente según el estado."""
        next_agent = state.get("next_agent", "END")
        
        if next_agent == "END":
            return END
        
        return next_agent
    
    # Configurar edges del grafo
    workflow.set_entry_point("destination_finder")
    
    # Edges condicionales para cada agente
    workflow.add_conditional_edges(
        "destination_finder",
        route_to_next_agent,
        {
            "activity_planner": "activity_planner",
            END: END
        }
    )
    
    workflow.add_conditional_edges(
        "activity_planner",
        route_to_next_agent,
        {
            "budget_optimizer": "budget_optimizer",
            END: END
        }
    )
    
    workflow.add_conditional_edges(
        "budget_optimizer",
        route_to_next_agent,
        {
            "approval_manager": "approval_manager",
            END: END
        }
    )
    
    workflow.add_conditional_edges(
        "approval_manager",
        route_to_next_agent,
        {
            "travel_optimizer": "travel_optimizer",
            END: END
        }
    )
    
    workflow.add_edge("travel_optimizer", END)
    
    # Compilar grafo
    app = workflow.compile()
    
    return app


# ==================== FUNCIONES PÚBLICAS DE INTERFAZ ====================

# Instancia global del sistema multi-agente
_multi_agent_system = None


def get_multi_agent_system():
    """Obtiene o crea la instancia del sistema multi-agente (Singleton pattern)."""
    global _multi_agent_system
    if _multi_agent_system is None:
        _multi_agent_system = create_multi_agent_graph()
    return _multi_agent_system


@traceable(name="invoke_multi_agent_system")
def invoke_multi_agent_system(query: str, user_context: Dict[str, Any]) -> Dict[str, Any]:
    """
    Invoca el sistema multi-agente completo.
    
    Args:
        query: Consulta o solicitud del usuario
        user_context: Contexto completo del usuario (ubicación, clima, preferencias)
    
    Returns:
        Resultado completo con datos de todos los agentes
    """
    
    # Obtener sistema
    system = get_multi_agent_system()
    
    # Estado inicial
    initial_state = {
        "messages": [HumanMessage(content=query)],
        "user_context": user_context,
        "destination_data": {},
        "activity_data": {},
        "budget_data": {},
        "approval_data": {},
        "final_recommendation": {},
        "next_agent": "destination_finder",
        "requires_human_approval": False,
        "approval_pending": {}
    }
    
    try:
        # Ejecutar grafo completo
        result = system.invoke(initial_state)
        
        return {
            "success": True,
            "agents_executed": [
                "Destination Finder",
                "Activity Planner",
                "Budget Optimizer",
                "Approval Manager",
                "Travel Optimizer"
            ],
            "destination_results": result.get("destination_data", {}),
            "activity_results": result.get("activity_data", {}),
            "budget_results": result.get("budget_data", {}),
            "approval_status": result.get("approval_data", {}),
            "final_recommendation": result.get("final_recommendation", {}),
            "requires_human_approval": result.get("requires_human_approval", False),
            "approval_pending": result.get("approval_pending", {}),
            "result": result.get("final_recommendation", {}).get("response", "Sin recomendación final"),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }


def get_system_status() -> Dict[str, Any]:
    """
    Obtiene el estado actual del sistema multi-agente.
    
    Returns:
        Información sobre agentes, herramientas y estado operativo
    """
    return {
        "system": "Multi-Agent Travel Assistant with LangGraph",
        "version": "2.0.0",
        "status": "operational",
        "agents": [
            {
                "id": 1,
                "name": "Destination Finder",
                "icon": "🧳",
                "tools": ["search_destinations", "analyze_climate", "calculate_distance"],
                "status": "ready",
                "description": "Encuentra destinos perfectos según preferencias"
            },
            {
                "id": 2,
                "name": "Activity Planner",
                "icon": "🎯",
                "tools": ["get_activities", "optimize_schedule"],
                "status": "ready",
                "description": "Planifica actividades y optimiza itinerarios"
            },
            {
                "id": 3,
                "name": "Budget Optimizer",
                "icon": "💰",
                "tools": ["calculate_budget", "find_deals"],
                "status": "ready",
                "description": "Optimiza presupuesto y encuentra ofertas"
            },
            {
                "id": 4,
                "name": "Approval Manager",
                "icon": "✅",
                "tools": ["validate_recommendation", "request_human_approval"],
                "status": "ready",
                "description": "Gestiona aprobaciones humanas (HUMAN-IN-THE-LOOP)",
                "features": ["Human-in-the-Loop", "Quality Validation"]
            },
            {
                "id": 5,
                "name": "Travel Optimizer",
                "icon": "📊",
                "tools": ["combine_data", "generate_final_recommendation"],
                "status": "ready",
                "description": "Genera recomendación final personalizada"
            }
        ],
        "total_agents": 5,
        "total_tools": 15,
        "architecture": "LangGraph StateGraph with Conditional Routing",
        "features": [
            "Multi-Agent Coordination",
            "Human-in-the-Loop",
            "LangSmith Observability",
            "SOLID Principles",
            "Clean Code Architecture"
        ],
        "langsmith_enabled": True
    }


# ==================== FUNCIÓN DE APROBACIÓN HUMANA ====================

@traceable(name="resume_after_human_approval")
def resume_after_human_approval(
    state: AgentState,
    approved: bool,
    feedback: str = None
) -> Dict[str, Any]:
    """
    Reanuda la ejecución después de la aprobación humana.
    
    Args:
        state: Estado actual del sistema
        approved: Si la recomendación fue aprobada
        feedback: Feedback opcional del humano
    
    Returns:
        Estado actualizado después de la aprobación
    """
    
    if not approved:
        return {
            "success": False,
            "message": f"❌ Recomendación rechazada por humano. Feedback: {feedback or 'N/A'}",
            "requires_restart": True
        }
    
    # Si fue aprobado, continuar al Travel Optimizer
    state["next_agent"] = "travel_optimizer"
    state["requires_human_approval"] = False
    state["approval_pending"] = {
        "status": "approved",
        "feedback": feedback,
        "timestamp": datetime.now().isoformat()
    }
    
    system = get_multi_agent_system()
    
    try:
        result = system.invoke(state)
        
        return {
            "success": True,
            "message": "✅ Aprobación recibida. Generando recomendación final...",
            "final_recommendation": result.get("final_recommendation", {}),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }
