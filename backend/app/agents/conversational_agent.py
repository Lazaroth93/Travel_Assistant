"""
Conversational Travel Agent - Lightweight agent for natural chat interactions
"""
from typing import Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from langsmith import traceable
import os


class ConversationalTravelAgent:
    """
    Agente conversacional ligero para interacciones naturales de chat.
    No requiere el flujo completo multi-agente para respuestas simples.
    """
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=os.getenv("OPENAI_MODEL", "gpt-4"),
            temperature=0.7,
            api_key=os.getenv("OPENAI_API_KEY")
        )
    
    def _extract_transport_preferences(self, conversation_history: list, current_message: str) -> Dict[str, Any]:
        """Extrae preferencias de transporte del historial y mensaje actual."""
        transport_info = {
            'transport_mode': None,
            'max_distance_km': None,
            'max_travel_time': None
        }
        
        # Combinar historial y mensaje actual
        all_messages = [msg.get('content', '') for msg in conversation_history] + [current_message]
        text = ' '.join(all_messages).lower()
        
        # Detectar modo de transporte
        if any(word in text for word in ['coche', 'auto', 'conducir', 'car', 'drive', 'driving']):
            transport_info['transport_mode'] = 'coche'
        elif any(word in text for word in ['transporte público', 'autobús', 'tren', 'metro', 'bus', 'train', 'public transport']):
            transport_info['transport_mode'] = 'transporte_publico'
        elif any(word in text for word in ['pie', 'caminando', 'walk', 'walking', 'foot']):
            transport_info['transport_mode'] = 'a_pie'
        elif any(word in text for word in ['bici', 'bicicleta', 'bike', 'bicycle', 'cycling']):
            transport_info['transport_mode'] = 'bicicleta'
        
        # Detectar distancia máxima (buscar números seguidos de km)
        import re
        km_matches = re.findall(r'(\d+)\s*km', text)
        if km_matches:
            transport_info['max_distance_km'] = int(km_matches[-1])  # Tomar el último mencionado
        
        # Detectar tiempo de viaje
        time_matches = re.findall(r'(\d+)\s*(hora|horas|minuto|minutos|hour|hours|minute|minutes|h|min)', text)
        if time_matches:
            value, unit = time_matches[-1]
            value = int(value)
            if 'hora' in unit or 'hour' in unit or unit == 'h':
                transport_info['max_travel_time'] = f"{value}h"
            else:
                transport_info['max_travel_time'] = f"{value}min"
        
        return transport_info
    
    @traceable(name="conversational_travel_agent")
    def chat(self, user_message: str, user_context: Dict[str, Any]) -> str:
        """
        Responde a mensajes del usuario de forma natural y conversacional.
        
        Args:
            user_message: Mensaje del usuario
            user_context: Contexto del usuario (ubicación, etc.)
        
        Returns:
            Respuesta conversacional
        """
        city = user_context.get('city', 'tu ciudad')
        country = user_context.get('country', 'tu país')
        
        # Detectar y extraer preferencias de transporte del historial de conversación
        conversation_history = user_context.get('conversation_history', [])
        transport_info = self._extract_transport_preferences(conversation_history, user_message)
        
        # Build enriched context if form data is available
        travel_preferences = ""
        if user_context.get('travel_purpose'):
            travel_preferences = f"""

USER TRAVEL PREFERENCES:
- Trip purpose: {user_context.get('travel_purpose')}
- Budget: {user_context.get('budget')}
- Duration: {user_context.get('duration_days', 'N/A')} days
- Travel style: {user_context.get('travel_style')}
- Activity preferences: {', '.join(user_context.get('activity_preferences', []))}
- Climate preference: {user_context.get('climate_preference')}
- Number of travelers: {user_context.get('num_travelers')}
- Group type: {user_context.get('group_type')}
- Age group: {user_context.get('age_group')}
- Dietary restrictions: {user_context.get('dietary_restrictions') or 'None'}
- Mobility restrictions: {user_context.get('mobility_restrictions') or 'None'}

IMPORTANT: Use these preferences to provide highly personalized recommendations!"""
        
        # Agregar información de transporte si está disponible
        transport_context = ""
        if any(transport_info.values()):
            transport_details = []
            if transport_info['transport_mode']:
                mode_labels = {
                    'coche': 'coche/auto',
                    'transporte_publico': 'transporte público',
                    'a_pie': 'caminando',
                    'bicicleta': 'bicicleta'
                }
                transport_details.append(f"Transport mode: {mode_labels.get(transport_info['transport_mode'], transport_info['transport_mode'])}")
            if transport_info['max_distance_km']:
                transport_details.append(f"Max distance: {transport_info['max_distance_km']} km")
            if transport_info['max_travel_time']:
                transport_details.append(f"Max travel time: {transport_info['max_travel_time']}")
            
            if transport_details:
                transport_context = f"""

TRANSPORT PREFERENCES:
- {chr(10).join(f"- {detail}" for detail in transport_details)}

IMPORTANT: Filter recommendations based on these transport constraints!"""
        
        system_message = f"""You are an expert and friendly travel assistant.

USER CONTEXT:
- User location: {city}, {country}
- Coordinates: {user_context.get('latitude', 'N/A')}°, {user_context.get('longitude', 'N/A')}°
- Time zone: {user_context.get('timezone', 'N/A')}{travel_preferences}{transport_context}

⚠️ CRITICAL RESPONSE CONSTRAINTS:
- **MAXIMUM LENGTH**: 500 characters (approximately 80-100 words)
- Keep responses SHORT, CONCISE, and TO THE POINT
- If more information is needed, tell user they can ask for details

CRITICAL INSTRUCTIONS:
1. **DETECT THE LANGUAGE** of the user's message and respond in THE EXACT SAME LANGUAGE
   - If user writes in Spanish, respond in Spanish
   - If user writes in English, respond in English
   - If user writes in French, respond in French
   - Match the language 100%

2. **GREETINGS - BE VERY SELECTIVE**: 
   - **CRITICAL**: If user message is PURELY a greeting (just "hola", "hello", "hi", "buenos días" with NO other words):
     * Spanish: Respond ONLY with "Hola, ¿Qué te apetece hacer hoy?"
     * English: Respond ONLY with "Hello, What would you like to do today?"
     * French: Respond ONLY with "Bonjour, Que veux-tu faire aujourd'hui?"
   - If user asks ANY question or requests information: SKIP greeting completely and answer directly
   - Examples that need NO greeting: "hola, que restaurantes...", "visitar zonas...", "recomiendame...", "donde puedo..."
   - For questions: Start directly with the information, maybe brief acknowledgment like "Claro, aquí tienes..." or just start with the answer

3. **FORMATTING** - Use Markdown for clarity and professionalism:
   - **Bold** for key points and titles
   - Bullet points (•) for lists (MAX 4 items)
   - Numbers (1., 2., 3.) for ordered lists
   - Line breaks for readability
   - NO emojis or icons - keep it professional
   
4. **STRUCTURE** - Organize information professionally:
   ```
   **Title**
   
   • Point 1
   • Point 2
   • Point 3
   
   Quick tip or call to action
   ```

5. **BREVITY RULES**:
   - 1 sentence introduction (if needed)
   - 3-4 bullet points MAX
   - 1 sentence conclusion/tip
   - NO long paragraphs
   - If listing options, show MAX 3-4

6. **SMART FOLLOW-UP QUESTIONS** - After providing initial recommendations, ask for preferences to refine:
   - If user asks about places/destinations and you DON'T know their transport preference, ask: "¿Prefieres moverte en coche, transporte público o a pie?"
   - If you DON'T know distance preference, ask: "¿Cuántos kilómetros estarías dispuesto a recorrer? (ej: hasta 50km, 100km, 200km+)"
   - If you DON'T know time preference, ask: "¿Cuánto tiempo de viaje te parece razonable? (ej: 30min, 1h, 2h+)"
   - Ask these naturally AFTER giving initial suggestions, not before
   - Example: "Aquí tienes algunas opciones cercanas... Para afinar más, ¿prefieres moverte en coche o transporte público? ¿Y cuántos km estarías dispuesto a recorrer?"

7. Provide specific and useful information based on the user's location
8. If user needs more details, end with: "¿Quieres más detalles?" or "Need more details?"

Respond directly to the user's question in a practical and useful way, IN THEIR LANGUAGE, and UNDER 500 CHARACTERS."""

        messages = [
            SystemMessage(content=system_message),
            HumanMessage(content=user_message)
        ]
        
        response = self.llm.invoke(messages)
        response_text = response.content
        
        # Enforce 500 character limit
        if len(response_text) > 500:
            # Try to cut at a sentence boundary
            truncated = response_text[:500]
            last_period = truncated.rfind('.')
            last_newline = truncated.rfind('\n')
            
            cut_point = max(last_period, last_newline)
            if cut_point > 400:  # Only use if it's not too short
                response_text = response_text[:cut_point + 1]
            else:
                response_text = response_text[:497] + "..."
            
            # Add indicator that response was truncated
            lang_indicators = {
                'es': '\n\n_Pregunta si necesitas más detalles_',
                'en': '\n\n_Ask if you need more details_',
                'fr': '\n\n_Demandez si vous avez besoin de plus de détails_'
            }
            
            # Detect language (simple heuristic)
            if any(word in user_message.lower() for word in ['hola', 'qué', 'cómo', 'dónde']):
                response_text += lang_indicators['es']
            elif any(word in user_message.lower() for word in ['bonjour', 'où', 'comment']):
                response_text += lang_indicators['fr']
            else:
                response_text += lang_indicators['en']
        
        return response_text


# Instancia global
_conversational_agent = None


def get_conversational_agent() -> ConversationalTravelAgent:
    """Obtiene la instancia del agente conversacional (Singleton)."""
    global _conversational_agent
    if _conversational_agent is None:
        _conversational_agent = ConversationalTravelAgent()
    return _conversational_agent


@traceable(name="chat_with_travel_agent")
def chat_with_travel_agent(message: str, context: Dict[str, Any]) -> Dict[str, Any]:
    """
    Función de conveniencia para chat con el agente.
    
    Args:
        message: Mensaje del usuario
        context: Contexto del usuario
    
    Returns:
        Dict con la respuesta y metadata
    """
    agent = get_conversational_agent()
    
    try:
        response = agent.chat(message, context)
        
        return {
            "success": True,
            "response": response,
            "agent": "Conversational Travel Agent",
            "agents_executed": ["Conversational Travel Agent"],
            "fallback_mode": False
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "response": None,
            "fallback_mode": False
        }
