"""Esquemas Pydantic para los endpoints de viaje."""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel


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