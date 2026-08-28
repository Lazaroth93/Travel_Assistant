"""
Servicio de contexto ambiental: clima, estación y geolocalización.
"""

import logging
from datetime import datetime
from typing import Any, Dict, Optional

import requests

logger = logging.getLogger(__name__)

# Mapeo de códigos de clima a descripciones
WEATHER_CODES = {
    0: "Despejado", 1: "Mayormente despejado", 2: "Parcialmente nublado",
    3: "Nublado", 45: "Neblina", 48: "Niebla",
    51: "Llovizna ligera", 53: "Llovizna moderada", 55: "Llovizna fuerte",
    61: "Lluvia ligera", 63: "Lluvia moderada", 65: "Lluvia fuerte",
    71: "Nevada ligera", 73: "Nevada moderada", 75: "Nevada fuerte",
    95: "Tormenta"
}

# Coordenadas por defecto (Madrid)
DEFAULT_COORDINATES = {"latitude": 40.4168, "longitude": -3.7038}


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

        weather_code = current.get("weather_code", 0)
        weather_description = WEATHER_CODES.get(weather_code, "Desconocido")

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


def _resolve_ip_location() -> Dict[str, Any]:
    """Obtiene ubicación por IP (con fallback a coordenadas por defecto)."""
    try:
        response = requests.get("https://ipapi.co/json/", timeout=5)
        data = response.json()
        return {
            "latitude": data.get("latitude", DEFAULT_COORDINATES["latitude"]),
            "longitude": data.get("longitude", DEFAULT_COORDINATES["longitude"]),
            "city": data.get("city", "Madrid"),
            "country": data.get("country_name", "España"),
            "timezone": data.get("timezone", "Europe/Madrid")
        }
    except Exception:
        return {
            "latitude": DEFAULT_COORDINATES["latitude"],
            "longitude": DEFAULT_COORDINATES["longitude"],
            "city": "Madrid",
            "country": "España",
            "timezone": "Europe/Madrid"
        }


def _reverse_geocode(latitude: float, longitude: float) -> Dict[str, Any]:
    """Geocodificación inversa (Nominatim) + detección de timezone por IP."""
    location = {"city": "Unknown", "country": "Unknown", "timezone": "UTC"}
    try:
        geocode_url = (
            f"https://nominatim.openstreetmap.org/reverse"
            f"?format=json&lat={latitude}&lon={longitude}&accept-language=es"
        )
        headers = {"User-Agent": "TravelAssistant/1.0"}
        geocode_response = requests.get(geocode_url, headers=headers, timeout=5)

        if geocode_response.status_code == 200:
            geocode_data = geocode_response.json()
            address = geocode_data.get("address", {})

            # Obtener ciudad (priorizar city, luego town, luego village)
            location["city"] = (
                address.get("city") or
                address.get("town") or
                address.get("village") or
                address.get("municipality") or
                address.get("state") or
                "Unknown"
            )
            location["country"] = address.get("country", "Unknown")

            # Obtener timezone de la respuesta de IP
            try:
                ip_response = requests.get("https://ipapi.co/json/", timeout=3)
                ip_data = ip_response.json()
                location["timezone"] = ip_data.get("timezone", "UTC")
            except Exception:
                location["timezone"] = "UTC"

    except Exception as geo_error:
        logger.warning(f"Geocoding error: {geo_error}")

    return location


async def resolve_location_context(
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Recopila el contexto completo del usuario: ubicación, clima, hora y estación.

    Si no se proporcionan coordenadas, intenta obtenerlas por IP.

    Returns:
        Diccionario de contexto con las claves: location, weather, time, season
    """
    if latitude is None or longitude is None:
        ip_location = _resolve_ip_location()
        latitude = ip_location["latitude"]
        longitude = ip_location["longitude"]
        location_info = {
            "latitude": latitude,
            "longitude": longitude,
            "city": ip_location["city"],
            "country": ip_location["country"],
            "timezone": ip_location["timezone"],
        }
    else:
        location_info = _reverse_geocode(latitude, longitude)
        location_info.update({"latitude": latitude, "longitude": longitude})

    # Obtener clima
    weather = await get_weather(latitude, longitude)

    # Obtener hora y estación
    now = datetime.now()
    current_time = now.isoformat()
    season = get_season_from_month(now.month, latitude)

    return {
        "location": location_info,
        "weather": weather,
        "time": current_time,
        "season": season,
    }