"""
Agente de viaje - Implementación simplificada y funcional
Compatible con la versión actual de LangGraph.
"""

import json
from typing import Any, Dict, Optional, TypedDict, Literal

from app.tools.travel_tools import (
    search_destinations,
    get_activities,
    get_destination_info,
    get_travel_recommendation
)


# ==================== ESTADO DEL AGENTE ====================
class TravelAgentState(TypedDict):
    """Estado del agente de viaje"""
    query: str
    current_destination: Optional[str]
    pending_approval: Optional[Dict[str, Any]]
    approval_required: bool
    result: Optional[str]
    tool_used: Optional[str]


# ==================== HERRAMIENTAS ====================
def search_destinations_tool(query: str, budget: Optional[str] = None) -> Dict[str, Any]:
    """Busca destinos de viaje."""
    return search_destinations(query, budget)


def get_activities_tool(destination: str, activity_type: Optional[str] = None) -> Dict[str, Any]:
    """Obtiene actividades de un destino."""
    return get_activities(destination, activity_type)


def get_destination_info_tool(destination: str) -> Dict[str, Any]:
    """Obtiene información de un destino."""
    return get_destination_info(destination)


def get_travel_recommendation_tool(budget: str, duration_days: int, preferences: str) -> Dict[str, Any]:
    """Genera recomendaciones de viaje."""
    return get_travel_recommendation(budget, duration_days, preferences)


# ==================== NODOS DEL GRAFO ====================
def agent_node(state: TravelAgentState) -> TravelAgentState:
    """Nodo principal - decide qué herramienta usar."""
    query = state.get("query", "")
    
    if "recomendación" in query.lower() or "sugier" in query.lower():
        return {
            **state,
            "tool_used": "recommendation",
            "approval_required": True,
            "pending_approval": {
                "status": "pending",
                "action": "travel_recommendation",
                "message": "Requiere aprobación humana"
            }
        }
    elif "actividad" in query.lower():
        state["tool_used"] = "activities"
    elif "información" in query.lower() or "info" in query.lower():
        state["tool_used"] = "destination_info"
    else:
        state["tool_used"] = "search"
    
    return state


def tools_node(state: TravelAgentState) -> TravelAgentState:
    """Ejecuta la herramienta seleccionada."""
    tool_used = state.get("tool_used", "search")
    query = state.get("query", "")
    
    try:
        result = None
        
        if tool_used == "search":
            result = search_destinations_tool(query, None)
        elif tool_used == "activities":
            result = get_activities_tool("Destino", None)
        elif tool_used == "destination_info":
            result = get_destination_info_tool("Destino")
        elif tool_used == "recommendation":
            result = get_travel_recommendation_tool("medio", 7, query)
        
        result_str = json.dumps(result, ensure_ascii=False) if result else "Sin resultados"
        
        return {**state, "result": result_str}
    except Exception as e:
        return {**state, "result": f"Error: {str(e)}"}


def human_approval_node(state: TravelAgentState) -> TravelAgentState:
    """Pausa para aprobación humana."""
    return {
        **state,
        "approval_required": True,
        "pending_approval": state.get("pending_approval", {
            "status": "pending",
            "message": "Requiere aprobación"
        })
    }


# ==================== GRAFO SIMPLE ====================
class SimpleGraph:
    """Implementación simplificada de grafo."""
    
    def __init__(self):
        self.nodes = {
            "agent": agent_node,
            "tools": tools_node,
            "human_approval": human_approval_node
        }
    
    def invoke(self, state: TravelAgentState, config: Optional[Dict[str, Any]] = None) -> TravelAgentState:
        """Ejecuta el grafo."""
        current = state.copy()
        
        # Paso 1: agent node
        current = self.nodes["agent"](current)
        
        # Paso 2: verificar si requiere aprobación
        if current.get("approval_required") and current.get("pending_approval"):
            current = self.nodes["human_approval"](current)
            return current
        
        # Paso 3: ejecutar herramienta
        if current.get("tool_used"):
            current = self.nodes["tools"](current)
        
        return current


# ==================== INSTANCIA GLOBAL ====================
travel_agent_graph = SimpleGraph()


# ==================== FUNCIONES PÚBLICAS ====================
def invoke_agent(query: str, config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Invoca el agente."""
    initial_state: TravelAgentState = {
        "query": query,
        "current_destination": None,
        "pending_approval": None,
        "approval_required": False,
        "result": None,
        "tool_used": None
    }
    
    result = travel_agent_graph.invoke(initial_state, config)
    return result


def resume_after_approval(
    state: TravelAgentState,
    approved: bool,
    feedback: Optional[str] = None,
    config: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Reanuda después de aprobación."""
    if not approved:
        state["approval_required"] = False
        state["result"] = f"❌ Rechazado. {feedback or ''}"
        return state
    
    state["approval_required"] = False
    
    if state.get("pending_approval", {}).get("action") == "travel_recommendation":
        state["tool_used"] = "recommendation"
    
    return travel_agent_graph.invoke(state, config)
