"""
Servicio de LLM que soporta múltiples proveedores (OpenAI, Grok/xAI).
Integrado con LangSmith para observabilidad y tracking.
"""

import requests
from typing import List, Dict, Any, Optional
from app.core.config import settings

# Importar LangSmith para tracking
try:
    from langsmith import traceable
    LANGSMITH_AVAILABLE = True
except ImportError:
    LANGSMITH_AVAILABLE = False
    def traceable(func):
        """Decorator fallback si LangSmith no está disponible"""
        return func


class LLMService:
    """Servicio unificado para interactuar con diferentes proveedores de LLM"""
    
    def __init__(self):
        self.provider = settings.LLM_PROVIDER
        self.api_key = settings.llm_api_key
        self.model = settings.llm_model
        self.temperature = settings.LLM_TEMPERATURE
        self.max_tokens = settings.LLM_MAX_TOKENS
        
        # Endpoints de API
        self.endpoints = {
            "openai": "https://api.openai.com/v1/chat/completions",
            "grok": "https://api.x.ai/v1/chat/completions"
        }
        
        # Configurar LangSmith si está habilitado
        if settings.LANGSMITH_ENABLED and LANGSMITH_AVAILABLE:
            import os
            os.environ["LANGCHAIN_TRACING_V2"] = "true"
            os.environ["LANGCHAIN_PROJECT"] = settings.LANGSMITH_PROJECT
            if settings.LANGSMITH_API_KEY:
                os.environ["LANGCHAIN_API_KEY"] = settings.LANGSMITH_API_KEY
    
    @traceable(name="llm_chat_completion")
    def chat_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Realiza una llamada al LLM para completar un chat.
        
        Args:
            messages: Lista de mensajes en formato [{"role": "user", "content": "..."}]
            temperature: Temperatura para la generación (sobrescribe config)
            max_tokens: Máximo de tokens (sobrescribe config)
        
        Returns:
            Respuesta del LLM en formato estandarizado
        """
        
        if not self.api_key:
            return {
                "error": f"No se encontró API key para {self.provider}",
                "content": "⚠️ API no configurada. Por favor configura tu API key.",
                "provider": self.provider
            }
        
        endpoint = self.endpoints.get(self.provider)
        if not endpoint:
            return {
                "error": f"Proveedor no soportado: {self.provider}",
                "content": "Error de configuración del proveedor"
            }
        
        # Preparar payload
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature if temperature is not None else self.temperature,
            "max_tokens": max_tokens if max_tokens is not None else self.max_tokens,
            "stream": False
        }
        
        # Headers
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        try:
            # Realizar llamada a la API
            response = requests.post(
                endpoint,
                json=payload,
                headers=headers,
                timeout=30
            )
            
            # Verificar respuesta
            if response.status_code == 200:
                data = response.json()
                
                # Extraer contenido según proveedor
                if self.provider in ["openai", "grok"]:
                    content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                    return {
                        "content": content,
                        "provider": self.provider,
                        "model": self.model,
                        "usage": data.get("usage", {}),
                        "raw_response": data
                    }
            else:
                error_data = response.json() if response.content else {}
                return {
                    "error": f"Error {response.status_code}",
                    "content": f"⚠️ Error en la API: {error_data.get('error', response.text)}",
                    "provider": self.provider,
                    "status_code": response.status_code
                }
                
        except requests.Timeout:
            return {
                "error": "Timeout",
                "content": "⚠️ La solicitud tardó demasiado tiempo. Intenta de nuevo.",
                "provider": self.provider
            }
        except Exception as e:
            return {
                "error": str(e),
                "content": f"⚠️ Error al contactar con {self.provider}: {str(e)}",
                "provider": self.provider
            }
    
    @traceable(name="generate_travel_recommendation")
    def generate_travel_recommendation(
        self,
        budget: str,
        duration_days: int,
        preferences: str,
        additional_context: str = ""
    ) -> str:
        """
        Genera recomendaciones de viaje usando el LLM.
        
        Args:
            budget: Presupuesto (bajo, medio, alto)
            duration_days: Duración en días
            preferences: Preferencias del usuario
            additional_context: Contexto adicional
        
        Returns:
            Recomendación generada por el LLM
        """
        
        messages = [
            {
                "role": "system",
                "content": """Eres un asistente de viajes experto. Tu trabajo es recomendar destinos 
                increíbles basándote en el presupuesto, duración y preferencias del usuario. 
                Proporciona recomendaciones detalladas, realistas y útiles."""
            },
            {
                "role": "user",
                "content": f"""Necesito recomendaciones de viaje con las siguientes características:
                
- Presupuesto: {budget}
- Duración: {duration_days} días
- Preferencias: {preferences}
{f'- Información adicional: {additional_context}' if additional_context else ''}

Por favor, recomiéndame 2-3 destinos ideales con:
1. Nombre del destino
2. Por qué es buena opción para mi presupuesto y preferencias
3. Principales atracciones
4. Estimación de costos
5. Mejor época para visitar"""
            }
        ]
        
        result = self.chat_completion(messages)
        return result.get("content", "No se pudo generar recomendación")
    
    @traceable(name="get_destination_info")
    def get_destination_info(self, destination: str) -> str:
        """
        Obtiene información detallada sobre un destino usando el LLM.
        
        Args:
            destination: Nombre del destino
        
        Returns:
            Información detallada del destino
        """
        
        messages = [
            {
                "role": "system",
                "content": "Eres un guía turístico experto con conocimiento actualizado sobre destinos de todo el mundo."
            },
            {
                "role": "user",
                "content": f"""Dame información completa y actualizada sobre {destination}:

1. Descripción general
2. Clima típico y mejor época para visitar
3. Principales atracciones turísticas (top 5)
4. Gastronomía típica
5. Consejos prácticos para viajeros
6. Rango de presupuesto estimado por día

Por favor, sé específico y proporciona información útil y actualizada."""
            }
        ]
        
        result = self.chat_completion(messages)
        return result.get("content", "No se pudo obtener información del destino")
    
    @traceable(name="search_destinations")
    def search_destinations(self, query: str, max_results: int = 5) -> str:
        """
        Busca destinos basándose en una consulta usando el LLM.
        
        Args:
            query: Consulta de búsqueda
            max_results: Número máximo de resultados
        
        Returns:
            Lista de destinos relevantes
        """
        
        messages = [
            {
                "role": "system",
                "content": "Eres un buscador de destinos turísticos experto."
            },
            {
                "role": "user",
                "content": f"""Busca y lista {max_results} destinos que coincidan con: "{query}"

Para cada destino proporciona:
- Nombre
- País
- Breve descripción (1-2 líneas)
- Por qué coincide con la búsqueda

Formato: Lista numerada clara y concisa."""
            }
        ]
        
        result = self.chat_completion(messages)
        return result.get("content", "No se encontraron destinos")
    
    @traceable(name="get_activities")
    def get_activities(self, destination: str, activity_type: Optional[str] = None) -> str:
        """
        Obtiene actividades disponibles en un destino usando el LLM.
        
        Args:
            destination: Nombre del destino
            activity_type: Tipo de actividad (opcional)
        
        Returns:
            Lista de actividades recomendadas
        """
        
        type_filter = f" de tipo '{activity_type}'" if activity_type else ""
        
        messages = [
            {
                "role": "system",
                "content": "Eres un experto en actividades turísticas y experiencias locales."
            },
            {
                "role": "user",
                "content": f"""Lista 5-7 actividades{type_filter} recomendadas en {destination}.

Para cada actividad incluye:
1. Nombre de la actividad
2. Descripción breve
3. Duración aproximada
4. Precio estimado
5. Nivel de dificultad/requisitos

Enfócate en experiencias auténticas y populares."""
            }
        ]
        
        result = self.chat_completion(messages)
        return result.get("content", "No se encontraron actividades")


# Instancia global del servicio
llm_service = LLMService()
