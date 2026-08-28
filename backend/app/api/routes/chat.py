"""Router de conversación: chat y feedback."""

import logging
from datetime import datetime
from typing import Any, Dict

from fastapi import APIRouter

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/chat")
async def chat_endpoint(request: Dict[str, Any]):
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

        user_context = {
            "latitude": location.get("latitude"),
            "longitude": location.get("longitude"),
            "city": location.get("city", "Unknown"),
            "country": location.get("country", "Unknown"),
            "timezone": location.get("timezone"),
            "conversation_history": conversation_history,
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

        result = None
        fallback_used = False

        try:
            if use_multi_agent:
                # Use Multi-Agent System (5 agents) for complex planning
                logger.info("Using Multi-Agent System for complex planning")
                try:
                    from app.agents.multi_agent_system import invoke_multi_agent_system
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

        response_text = ""
        if result.get("success"):
            response_text = result.get("response", "")
            if not response_text:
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
        except Exception:
            return {
                "success": False,
                "error": str(e),
                "response": "I encountered an error processing your message. Please try again."
            }


@router.post("/feedback")
async def submit_feedback(request: Dict[str, Any]):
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

        feedback_data = {
            "rating": rating,
            "message_count": message_count,
            "conversation_id": conversation_id,
            "feedback_text": feedback_text,
            "location": user_location,
            "timestamp": datetime.now().isoformat()
        }

        logger.info(f"User feedback received: {feedback_data}")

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