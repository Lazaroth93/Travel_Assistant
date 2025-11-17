"""
Fallback response system for when OpenAI is unavailable.
Provides intelligent mock responses based on user queries.
"""
from typing import Dict, Any
import json


class FallbackAgent:
    """Provides fallback responses when LLM is unavailable."""
    
    @staticmethod
    def get_destination_response(query: str, context: Dict[str, Any]) -> str:
        """Generate destination recommendations based on context."""
        city = context.get('city', 'your city')
        country = context.get('country', 'your country')
        
        responses = {
            'paris': f"""Based on your location in {city}, {country}, here are my top recommendations:

**Cultural Highlights:**
• The Louvre Museum - World's largest art museum with the Mona Lisa
• Eiffel Tower - Iconic landmark with breathtaking views
• Notre-Dame Cathedral - Gothic architectural masterpiece
• Sacré-Cœur Basilica - Beautiful hilltop church in Montmartre

**Dining & Food:**
• Le Marais - Historic district with charming bistros
• Latin Quarter - Student area with affordable restaurants
• Champs-Élysées - Upscale dining and cafes

**Experiences:**
• Seine River Cruise - See Paris from the water
• Montmartre Walking Tour - Artists' quarter with street performers
• Palace of Versailles - Day trip to Louis XIV's magnificent palace

**Travel Tips:**
• Best time to visit: April-June or September-October
• Metro is the easiest way to get around
• Book Louvre tickets online to skip lines
• Try authentic croissants at local boulangeries

Would you like specific recommendations for restaurants, hotels, or activities?""",
            
            'default': f"""Based on your location in {city}, {country}, I can help you discover amazing places!

Here are some suggestions:

**Nearby Attractions:**
Explore local landmarks, museums, and cultural sites in {city}. Each city has its unique charm and hidden gems waiting to be discovered.

**Food & Dining:**
Try local cuisine and visit popular restaurants in your area. Food is a great way to experience culture!

**Activities:**
Look for local events, festivals, and activities happening in {city} this season.

**Budget Tips:**
• Free walking tours are available in most major cities
• Visit during off-peak hours for better deals
• Check local tourism websites for discount passes

Would you like more specific recommendations? Just ask about:
• Best restaurants in {city}
• Weekend trip ideas from {city}
• Cultural activities and museums
• Outdoor activities and nature spots
"""
        }
        
        # Determine which response to use
        query_lower = query.lower()
        if 'paris' in query_lower or city.lower() == 'paris':
            return responses['paris']
        else:
            return responses['default']
    
    @staticmethod
    def get_general_response(query: str, context: Dict[str, Any]) -> str:
        """Generate general travel advice based on query."""
        city = context.get('city', 'your city')
        
        query_lower = query.lower()
        
        # Restaurant queries
        if any(word in query_lower for word in ['restaurant', 'food', 'eat', 'dining', 'cafe']):
            return f"""**Best Dining Options in {city}:**

I'd recommend exploring these areas:

**For Local Cuisine:**
• Visit the historic center for authentic traditional restaurants
• Check TripAdvisor or Google Maps for top-rated spots
• Ask locals for their favorite hidden gems

**For Various Budgets:**
• Budget: Street food markets and local cafes
• Mid-range: Neighborhood bistros and family restaurants  
• Upscale: Fine dining in the city center

**Pro Tips:**
• Make reservations for popular restaurants
• Try local specialties and seasonal dishes
• Explore food markets for fresh ingredients

Would you like recommendations for a specific cuisine type?"""

        # Weekend trip queries
        elif any(word in query_lower for word in ['weekend', 'trip', 'getaway', 'short']):
            return f"""**Weekend Trip Ideas from {city}:**

Here are some great options for a quick getaway:

**Within 2-3 Hours:**
• Explore nearby cities with rich history
• Visit natural parks or coastal areas
• Discover charming small towns

**Planning Tips:**
• Friday evening departure, Sunday return
• Book accommodation in advance
• Check train/bus schedules for best connections

**What to Pack:**
• Comfortable walking shoes
• Light layers for changing weather
• Camera for memorable moments
• Local currency and travel documents

Would you like suggestions for specific destinations or activities?"""

        # Activities queries
        elif any(word in query_lower for word in ['activity', 'activities', 'things to do', 'what to']):
            return f"""**Top Activities in {city}:**

**Cultural Experiences:**
• Visit museums and art galleries
• Attend local theater or music performances
• Join guided walking tours

**Outdoor Activities:**
• Explore parks and gardens
• Bike tours around the city
• River cruises or boat trips

**Local Experiences:**
• Food tours and cooking classes
• Shopping in local markets
• Attend festivals or special events

**For Different Groups:**
• Families: Interactive museums, parks, playgrounds
• Couples: Romantic walks, fine dining, sunset views
• Solo travelers: Group tours, cafe culture, photography walks

Need more specific recommendations?"""

        # Default response
        else:
            return f"""I'm here to help with your travel planning!

I can assist you with:

**Destinations** - Find the perfect place to visit
**Restaurants** - Discover great dining options
**Activities** - Plan things to do and see
**Budget** - Get cost estimates and deals
**Accommodation** - Find places to stay

Just ask me about:
• "What should I visit in {city}?"
• "Best restaurants near me"
• "Plan a weekend trip"
• "Activities for families"
• "Budget travel tips"

What would you like to know?"""


def get_fallback_response(query: str, user_context: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate a fallback response when OpenAI is unavailable.
    
    Args:
        query: User's question
        user_context: User location and context
    
    Returns:
        Formatted response matching the multi-agent system structure
    """
    agent = FallbackAgent()
    
    # Determine if it's a destination query
    if any(word in query.lower() for word in ['visit', 'destination', 'place', 'see', 'attraction']):
        response = agent.get_destination_response(query, user_context)
        agents = ["Destination Finder", "Travel Optimizer"]
    else:
        response = agent.get_general_response(query, user_context)
        agents = ["Travel Optimizer"]
    
    return {
        "success": True,
        "agents_executed": agents,
        "destination_results": {"status": "fallback_mode"},
        "activity_results": {"status": "fallback_mode"},
        "budget_results": {"status": "fallback_mode"},
        "approval_status": {},
        "final_recommendation": {
            "response": response,
            "agent": "Fallback System",
            "timestamp": None,
            "status": "completed"
        },
        "requires_human_approval": False,
        "approval_pending": {},
        "result": response,
        "timestamp": None,
        "fallback_mode": True
    }
