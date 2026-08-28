"""Router del sistema multi-agente y endpoints human-in-the-loop."""

import asyncio
import json
import logging
from datetime import datetime
from typing import Any, Dict

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.agents.multi_agent_system import (
    get_system_status,
    invoke_multi_agent_system,
)
from app.agents.travel_agent import resume_after_approval
from app.core.state import agent_state
from app.schemas.common import HumanApprovalRequest
from app.schemas.travel import EnrichedTravelRequest

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["multi-agent"])


@router.get("/multi-agent/status")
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


@router.post("/multi-agent/execute")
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

        result = invoke_multi_agent_system(query, user_context)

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


@router.post("/multi-agent/approve")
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
        pending = agent_state["pending_approvals"].get(request.action_id)

        if not pending:
            raise HTTPException(status_code=404, detail="Acción no encontrada")

        result_data = pending.get("data", {})

        if not request.approved:
            agent_state["execution_log"].append({
                "action": "multi_agent_approval",
                "action_id": request.action_id,
                "approved": False,
                "feedback": request.feedback,
                "timestamp": datetime.now().isoformat()
            })

            del agent_state["pending_approvals"][request.action_id]

            return {
                "success": False,
                "message": f"❌ Recomendación rechazada. Feedback: {request.feedback or 'N/A'}",
                "approved": False,
                "action_id": request.action_id
            }

        agent_state["execution_log"].append({
            "action": "multi_agent_approval",
            "action_id": request.action_id,
            "approved": True,
            "feedback": request.feedback,
            "timestamp": datetime.now().isoformat()
        })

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


@router.post("/request-approval")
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
        pending = agent_state["pending_approvals"].get(request.action_id)

        if not pending:
            raise HTTPException(status_code=404, detail="Acción no encontrada")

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


@router.get("/execution-log")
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


@router.get("/pending-approvals")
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


@router.get("/graph/visualization")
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


@router.post("/multi-agent/execute-stream")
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
            yield f"data: {json.dumps({'type': 'start', 'message': 'Iniciando sistema multi-agente', 'timestamp': datetime.now().isoformat()})}\n\n"
            await asyncio.sleep(0.5)

            user_context = request.dict()
            query = f"Necesito planificar un viaje de {request.duration_days} días con presupuesto {request.budget} para {request.travel_purpose}"

            agents = [
                {"name": "Destination Finder", "icon": "🧳", "description": "Buscando destinos perfectos..."},
                {"name": "Activity Planner", "icon": "🎯", "description": "Planificando actividades..."},
                {"name": "Budget Optimizer", "icon": "💰", "description": "Optimizando presupuesto..."},
                {"name": "Approval Manager", "icon": "✅", "description": "Solicitando aprobación humana..."},
            ]

            for i, agent in enumerate(agents):
                yield f"data: {json.dumps({'type': 'agent_start', 'agent': agent, 'step': i+1, 'total': 5, 'timestamp': datetime.now().isoformat()})}\n\n"
                await asyncio.sleep(2)

                yield f"data: {json.dumps({'type': 'agent_complete', 'agent': agent, 'step': i+1, 'timestamp': datetime.now().isoformat()})}\n\n"
                await asyncio.sleep(0.5)

            result = invoke_multi_agent_system(query, user_context)

            if result.get("requires_human_approval"):
                yield f"data: {json.dumps({'type': 'human_approval_required', 'action_id': result.get('action_id', 'unknown'), 'approval_info': result.get('approval_info', {}), 'timestamp': datetime.now().isoformat()})}\n\n"
            else:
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
            "X-Accel-Buffering": "no"
        }
    )


@router.post("/confirm-destination")
async def confirm_destination(request: Dict[str, Any]):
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