"""
Advanced tools for the Travel Assistant multi-agent system.
Inspired by LangGraph best practices from react-agent and langgraph examples.

These tools provide rich, context-aware functionality for travel planning.
"""

from typing import Dict, Any, List, Optional
from langchain.tools import tool
from langsmith import traceable
from datetime import datetime, timedelta
import json
import random


# ==================== DESTINATION RESEARCH TOOLS ====================

@tool
@traceable(name="search_real_destinations")
def search_real_destinations(
    user_location: str,
    budget: str,
    climate_preference: str,
    travel_style: str,
    duration_days: int
) -> str:
    """
    Advanced destination search combining multiple factors.
    
    Args:
        user_location: User's current location (city, country)
        budget: Budget level (low/medium/high)
        climate_preference: Preferred climate (hot/cold/mild)
        travel_style: Travel style (luxury/budget/eco/adventure)
        duration_days: Trip duration in days
    
    Returns:
        Detailed JSON with top 5 destinations including scores
    """
    
    # Simulated comprehensive destination database
    destinations = {
        "hot": {
            "low": [
                {
                    "name": "Playa del Carmen, Mexico",
                    "country": "Mexico",
                    "avgTemp": 28,
                    "bestMonths": ["Nov", "Dec", "Jan", "Feb", "Mar"],
                    "flightTime": "4-6 hours",
                    "highlights": ["Caribbean beaches", "Mayan ruins", "Cenotes"],
                    "avgDailyCost": 50,
                    "matchScore": 95
                },
                {
                    "name": "Bali, Indonesia",
                    "country": "Indonesia",
                    "avgTemp": 27,
                    "bestMonths": ["Apr", "May", "Jun", "Jul", "Aug", "Sep"],
                    "flightTime": "20-24 hours",
                    "highlights": ["Temples", "Rice terraces", "Beaches", "Yoga retreats"],
                    "avgDailyCost": 45,
                    "matchScore": 92
                }
            ],
            "medium": [
                {
                    "name": "Santorini, Greece",
                    "country": "Greece",
                    "avgTemp": 26,
                    "bestMonths": ["May", "Jun", "Sep", "Oct"],
                    "flightTime": "8-10 hours",
                    "highlights": ["Caldera views", "White architecture", "Wine tasting"],
                    "avgDailyCost": 120,
                    "matchScore": 94
                },
                {
                    "name": "Phuket, Thailand",
                    "country": "Thailand",
                    "avgTemp": 28,
                    "bestMonths": ["Nov", "Dec", "Jan", "Feb", "Mar", "Apr"],
                    "flightTime": "18-22 hours",
                    "highlights": ["Island hopping", "Thai cuisine", "Diving"],
                    "avgDailyCost": 80,
                    "matchScore": 90
                }
            ],
            "high": [
                {
                    "name": "Maldives",
                    "country": "Maldives",
                    "avgTemp": 29,
                    "bestMonths": ["Nov", "Dec", "Jan", "Feb", "Mar", "Apr"],
                    "flightTime": "14-18 hours",
                    "highlights": ["Overwater villas", "Diving", "Luxury resorts"],
                    "avgDailyCost": 350,
                    "matchScore": 98
                }
            ]
        },
        "mild": {
            "low": [
                {
                    "name": "Lisbon, Portugal",
                    "country": "Portugal",
                    "avgTemp": 19,
                    "bestMonths": ["Apr", "May", "Sep", "Oct"],
                    "flightTime": "2-3 hours",
                    "highlights": ["Historic trams", "Pastéis de Nata", "Fado music"],
                    "avgDailyCost": 60,
                    "matchScore": 93
                }
            ],
            "medium": [
                {
                    "name": "Barcelona, Spain",
                    "country": "Spain",
                    "avgTemp": 20,
                    "bestMonths": ["Apr", "May", "Jun", "Sep", "Oct"],
                    "flightTime": "2-3 hours",
                    "highlights": ["Gaudí architecture", "Mediterranean cuisine", "Beaches"],
                    "avgDailyCost": 100,
                    "matchScore": 96
                }
            ],
            "high": [
                {
                    "name": "Tuscany, Italy",
                    "country": "Italy",
                    "avgTemp": 21,
                    "bestMonths": ["May", "Jun", "Sep", "Oct"],
                    "flightTime": "2-3 hours",
                    "highlights": ["Wine regions", "Renaissance art", "Countryside villas"],
                    "avgDailyCost": 180,
                    "matchScore": 97
                }
            ]
        }
    }
    
    # Select destinations based on criteria
    matching_destinations = destinations.get(climate_preference, {}).get(budget, [])
    
    # Add context-specific scoring
    for dest in matching_destinations:
        dest["distanceFromUser"] = "Calculated from " + user_location
        dest["recommendedForDuration"] = duration_days >= 5
        dest["travelStyleMatch"] = travel_style
    
    result = {
        "searchCriteria": {
            "userLocation": user_location,
            "budget": budget,
            "climatePreference": climate_preference,
            "travelStyle": travel_style,
            "duration": f"{duration_days} days"
        },
        "totalFound": len(matching_destinations),
        "destinations": matching_destinations[:5],
        "searchTimestamp": datetime.now().isoformat()
    }
    
    return json.dumps(result, indent=2)


@tool
@traceable(name="get_destination_weather_forecast")
def get_destination_weather_forecast(destination: str, travel_month: str) -> str:
    """
    Get detailed weather forecast for a destination during travel period.
    
    Args:
        destination: Destination name
        travel_month: Month of travel (e.g., "December")
    
    Returns:
        Weather forecast data including temperature, precipitation, and best times
    """
    
    # Simulated weather API response
    weather_data = {
        "destination": destination,
        "month": travel_month,
        "averageTemperature": {"high": 28, "low": 22, "unit": "°C"},
        "precipitation": {"avgDays": 5, "type": "Light rain"},
        "humidity": "65%",
        "sunlightHours": 8,
        "seaTemperature": 26 if "beach" in destination.lower() else None,
        "clothingRecommendation": ["Light summer clothes", "Sunscreen", "Sunglasses"],
        "bestTimeToVisit": "Morning and late afternoon to avoid midday heat",
        "weatherWarnings": [],
        "forecast": {
            "week1": {"condition": "Mostly sunny", "temp": 28},
            "week2": {"condition": "Partly cloudy", "temp": 27},
            "week3": {"condition": "Sunny", "temp": 29},
            "week4": {"condition": "Occasional showers", "temp": 26}
        }
    }
    
    return json.dumps(weather_data, indent=2)


# ==================== ACTIVITY PLANNING TOOLS ====================

@tool
@traceable(name="find_activities_by_interests")
def find_activities_by_interests(
    destination: str,
    interests: List[str],
    age_group: str,
    group_type: str
) -> str:
    """
    Find personalized activities based on traveler interests and demographics.
    
    Args:
        destination: Destination name
        interests: List of interests (e.g., ["culture", "food", "adventure"])
        age_group: Age group of travelers
        group_type: Type of group (solo/couple/family/friends)
    
    Returns:
        Curated list of activities with booking info and pricing
    """
    
    activities_database = {
        "culture": [
            {
                "name": "Historical Walking Tour",
                "duration": "3 hours",
                "price": 25,
                "difficulty": "Easy",
                "bestFor": ["couple", "solo", "friends"],
                "includesGuide": True,
                "bookingRequired": True
            },
            {
                "name": "Museum Day Pass",
                "duration": "Full day",
                "price": 35,
                "difficulty": "Easy",
                "bestFor": ["all"],
                "includesGuide": False,
                "bookingRequired": False
            }
        ],
        "food": [
            {
                "name": "Street Food Tour",
                "duration": "2.5 hours",
                "price": 45,
                "difficulty": "Easy",
                "bestFor": ["couple", "solo", "friends"],
                "includesGuide": True,
                "bookingRequired": True
            },
            {
                "name": "Cooking Class",
                "duration": "4 hours",
                "price": 75,
                "difficulty": "Moderate",
                "bestFor": ["couple", "friends", "family"],
                "includesGuide": True,
                "bookingRequired": True
            }
        ],
        "adventure": [
            {
                "name": "Zip-lining Experience",
                "duration": "2 hours",
                "price": 60,
                "difficulty": "Moderate",
                "bestFor": ["solo", "friends", "couple"],
                "includesGuide": True,
                "bookingRequired": True
            }
        ],
        "nature": [
            {
                "name": "Hiking Trail Expedition",
                "duration": "5 hours",
                "price": 40,
                "difficulty": "Moderate",
                "bestFor": ["solo", "friends", "couple"],
                "includesGuide": True,
                "bookingRequired": True
            }
        ]
    }
    
    # Filter activities by interests
    matching_activities = []
    for interest in interests:
        if interest.lower() in activities_database:
            activities = activities_database[interest.lower()]
            for activity in activities:
                if group_type in activity["bestFor"] or "all" in activity["bestFor"]:
                    activity["category"] = interest
                    matching_activities.append(activity)
    
    result = {
        "destination": destination,
        "searchCriteria": {
            "interests": interests,
            "ageGroup": age_group,
            "groupType": group_type
        },
        "totalActivities": len(matching_activities),
        "activities": matching_activities,
        "bookingTips": [
            "Book popular activities 1-2 weeks in advance",
            "Morning activities tend to be less crowded",
            "Check for group discounts"
        ]
    }
    
    return json.dumps(result, indent=2)


@tool
@traceable(name="create_day_by_day_itinerary")
def create_day_by_day_itinerary(
    destination: str,
    duration_days: int,
    activities: List[str],
    pace: str = "moderate"
) -> str:
    """
    Create a detailed day-by-day itinerary optimizing time and energy.
    
    Args:
        destination: Destination name
        duration_days: Number of days
        activities: List of selected activities
        pace: Pace preference (relaxed/moderate/intense)
    
    Returns:
        Complete itinerary with timing, locations, and logistics
    """
    
    itinerary = {
        "destination": destination,
        "totalDays": duration_days,
        "pace": pace,
        "dailyPlans": []
    }
    
    for day in range(1, min(duration_days + 1, 8)):  # Max 7 days in sample
        daily_plan = {
            "day": day,
            "theme": ["Exploration", "Adventure", "Relaxation", "Culture"][day % 4],
            "schedule": {
                "morning": {
                    "time": "9:00 AM - 12:00 PM",
                    "activity": activities[0] if activities else "Free time",
                    "notes": "Best time for outdoor activities"
                },
                "afternoon": {
                    "time": "2:00 PM - 5:00 PM",
                    "activity": activities[1] if len(activities) > 1 else "Exploration",
                    "notes": "After siesta time"
                },
                "evening": {
                    "time": "7:00 PM - 10:00 PM",
                    "activity": "Dinner and local experience",
                    "notes": "Try local restaurant recommendations"
                }
            },
            "meals": {
                "breakfast": "Hotel/Local café",
                "lunch": "Near activity location",
                "dinner": "Featured restaurant"
            },
            "estimatedCost": 80 + (day * 5)
        }
        itinerary["dailyPlans"].append(daily_plan)
    
    itinerary["pacingTips"] = [
        f"This {pace} pace allows for flexibility",
        "Keep one day light for spontaneous exploration",
        "Book dinner reservations in advance"
    ]
    
    return json.dumps(itinerary, indent=2)


# ==================== BUDGET OPTIMIZATION TOOLS ====================

@tool
@traceable(name="calculate_comprehensive_budget")
def calculate_comprehensive_budget(
    destination: str,
    duration_days: int,
    num_travelers: int,
    accommodation_level: str,
    activities: List[str]
) -> str:
    """
    Calculate detailed budget breakdown for the entire trip.
    
    Args:
        destination: Destination name
        duration_days: Trip duration
        num_travelers: Number of travelers
        accommodation_level: Accommodation quality (budget/mid-range/luxury)
        activities: List of planned activities
    
    Returns:
        Comprehensive budget with breakdown and tips
    """
    
    # Base costs per category
    accommodation_costs = {
        "budget": 30,
        "mid-range": 80,
        "luxury": 200
    }
    
    daily_accommodation = accommodation_costs.get(accommodation_level, 80)
    
    budget_breakdown = {
        "destination": destination,
        "travelers": num_travelers,
        "duration": f"{duration_days} days",
        "breakdown": {
            "flights": {
                "perPerson": 400,
                "total": 400 * num_travelers,
                "notes": "Round-trip estimate"
            },
            "accommodation": {
                "perNight": daily_accommodation,
                "totalNights": duration_days - 1,
                "total": daily_accommodation * (duration_days - 1),
                "level": accommodation_level
            },
            "meals": {
                "perDay": 40,
                "total": 40 * duration_days * num_travelers,
                "breakdown": {
                    "breakfast": 10,
                    "lunch": 12,
                    "dinner": 18
                }
            },
            "activities": {
                "estimated": len(activities) * 50,
                "plannedActivities": len(activities)
            },
            "transportation": {
                "local": 15 * duration_days,
                "notes": "Public transport and taxis"
            },
            "miscellaneous": {
                "amount": 100,
                "includes": ["Souvenirs", "Tips", "Emergency fund"]
            }
        }
    }
    
    # Calculate totals
    total = (
        budget_breakdown["breakdown"]["flights"]["total"] +
        budget_breakdown["breakdown"]["accommodation"]["total"] +
        budget_breakdown["breakdown"]["meals"]["total"] +
        budget_breakdown["breakdown"]["activities"]["estimated"] +
        budget_breakdown["breakdown"]["transportation"]["local"] +
        budget_breakdown["breakdown"]["miscellaneous"]["amount"]
    )
    
    budget_breakdown["summary"] = {
        "totalCost": total,
        "perPerson": total / num_travelers if num_travelers > 1 else total,
        "dailyAverage": total / duration_days,
        "currency": "USD"
    }
    
    budget_breakdown["savingTips"] = [
        "Book flights 2-3 months in advance for best prices",
        f"Consider {accommodation_level} accommodation for balance of comfort and cost",
        "Use public transportation when possible",
        "Eat at local restaurants away from tourist areas",
        "Look for activity combo deals"
    ]
    
    return json.dumps(budget_breakdown, indent=2)


@tool
@traceable(name="find_best_travel_deals")
def find_best_travel_deals(
    destination: str,
    travel_month: str,
    flexibility_days: int = 3
) -> str:
    """
    Find best deals for flights and accommodations with flexible dates.
    
    Args:
        destination: Destination name
        travel_month: Preferred travel month
        flexibility_days: Days of flexibility for better deals
    
    Returns:
        Best deals with savings compared to peak prices
    """
    
    deals = {
        "destination": destination,
        "searchMonth": travel_month,
        "flexibilityDays": flexibility_days,
        "flightDeals": [
            {
                "airline": "Budget Air",
                "price": 380,
                "savings": 120,
                "departureDate": "2025-12-15",
                "returnDate": "2025-12-22",
                "notes": "Red-eye flight, 1 stop"
            },
            {
                "airline": "Premium Airways",
                "price": 520,
                "savings": 80,
                "departureDate": "2025-12-16",
                "returnDate": "2025-12-23",
                "notes": "Direct flight, morning departure"
            }
        ],
        "accommodationDeals": [
            {
                "name": "Seaside Resort",
                "type": "Hotel",
                "originalPrice": 150,
                "dealPrice": 110,
                "savings": 40,
                "rating": 4.5,
                "amenities": ["Pool", "Beach access", "Breakfast included"]
            },
            {
                "name": "Downtown Apartment",
                "type": "Airbnb",
                "originalPrice": 90,
                "dealPrice": 70,
                "savings": 20,
                "rating": 4.7,
                "amenities": ["Kitchen", "City center", "Workspace"]
            }
        ],
        "packageDeals": [
            {
                "provider": "Travel Package Co.",
                "includes": ["Flight", "Hotel", "Airport transfer"],
                "price": 950,
                "savings": 200,
                "notes": "7-night package"
            }
        ],
        "bestTimeToBook": {
            "flights": f"{flexibility_days} days flexibility can save up to 25%",
            "hotels": "Book 30-60 days in advance for best rates",
            "activities": "Last-minute deals available on booking platforms"
        }
    }
    
    total_potential_savings = sum([
        deal["savings"] for deal in deals["flightDeals"]
    ]) + sum([
        deal["savings"] for deal in deals["accommodationDeals"]
    ])
    
    deals["summary"] = {
        "totalPotentialSavings": total_potential_savings,
        "recommendation": "Book the Budget Air flight + Seaside Resort for best value"
    }
    
    return json.dumps(deals, indent=2)


# Export all tools
__all__ = [
    'search_real_destinations',
    'get_destination_weather_forecast',
    'find_activities_by_interests',
    'create_day_by_day_itinerary',
    'calculate_comprehensive_budget',
    'find_best_travel_deals'
]
