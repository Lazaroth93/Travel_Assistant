"""
Modelo de estado para el agente de viaje.
Compatible con LangGraph StateGraph.
"""

from typing import Any, Dict, List, Optional
from enum import Enum


class MessageRole(str, Enum):
    """Roles de mensaje en el agente"""
    HUMAN = "human"
    AI = "ai"
    TOOL = "tool"
    TOOL_ERROR = "tool_error"
    HUMAN_APPROVAL = "human_approval"


class TravelAgentMessage(Dict[str, Any]):
    """Mensaje del agente"""
    pass


class TravelAgentState:
    """
    Estado del agente de viaje para LangGraph.
    
    Atributos:
        messages: Lista de mensajes en la conversación
        current_destination: Destino actualmente seleccionado
        user_preferences: Preferencias del usuario
        pending_approval: Acciones pendientes de aprobación
        is_complete: Si la conversación está completa
        tool_results: Resultados de herramientas ejecutadas
    """
    
    def __init__(
        self,
        messages: List[Dict[str, Any]] = None,
        current_destination: Optional[str] = None,
        user_preferences: Optional[Dict[str, Any]] = None,
        pending_approval: Optional[Dict[str, Any]] = None,
        is_complete: bool = False,
        tool_results: Optional[Dict[str, Any]] = None,
    ):
        self.messages = messages or []
        self.current_destination = current_destination
        self.user_preferences = user_preferences or {}
        self.pending_approval = pending_approval
        self.is_complete = is_complete
        self.tool_results = tool_results or {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Convierte el estado a diccionario"""
        return {
            "messages": self.messages,
            "current_destination": self.current_destination,
            "user_preferences": self.user_preferences,
            "pending_approval": self.pending_approval,
            "is_complete": self.is_complete,
            "tool_results": self.tool_results,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TravelAgentState":
        """Crea un estado desde un diccionario"""
        return cls(**data)


class AgentToolCall:
    """Llamada a herramienta del agente"""
    
    def __init__(
        self,
        tool_name: str,
        tool_input: Dict[str, Any],
        tool_id: str = "",
    ):
        self.tool_name = tool_name
        self.tool_input = tool_input
        self.tool_id = tool_id
    
    def to_dict(self) -> Dict[str, Any]:
        """Convierte a diccionario"""
        return {
            "tool_name": self.tool_name,
            "tool_input": self.tool_input,
            "tool_id": self.tool_id,
        }


class AgentResponse:
    """Respuesta del agente"""
    
    def __init__(
        self,
        content: str,
        tool_calls: List[AgentToolCall] = None,
        approval_required: bool = False,
    ):
        self.content = content
        self.tool_calls = tool_calls or []
        self.approval_required = approval_required
    
    def to_dict(self) -> Dict[str, Any]:
        """Convierte a diccionario"""
        return {
            "content": self.content,
            "tool_calls": [tc.to_dict() for tc in self.tool_calls],
            "approval_required": self.approval_required,
        }
