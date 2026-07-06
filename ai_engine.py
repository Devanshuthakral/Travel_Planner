import os
import urllib.parse
from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel, Field
from typing import List

load_dotenv()

# Updated Transport Schema to support Flights, Trains, and Buses dynamically
class TransportOption(BaseModel):
    transport_type: str  # Flight, Train, Bus
    option_type: str     # Cheapest, Fastest, Most Comfortable
    operator_or_airline: str  # e.g., Indigo, IRCTC (Rajdhani), RedBus (Zingbus)
    price: int

class HotelOption(BaseModel):
    name: str
    rating: float
    price_per_night: int
    amenities: List[str]

class FoodOption(BaseModel):
    name: str
    food_type: str  # Veg, Sea Food, Street Food
    rating: float
    avg_cost_per_person: int

class DayPlan(BaseModel):
    day: int
    activities: List[str]

class BudgetBreakdown(BaseModel):
    transport: int  # Combined transport allocation
    hotel: int
    food: int
    local_sightseeing: int
    activities: int
    total: int

class TravelPlan(BaseModel):
    destination: str
    days: int
    budget_breakdown: BudgetBreakdown
    transport_options: List[TransportOption]  # Replaced flights with generic transport
    hotels: List[HotelOption]
    food_recommendations: List[FoodOption]
    itinerary: List[DayPlan]

# --- DYNAMIC DEEP LINK GENERATORS ---
def get_transport_redirect_url(transport_type: str, destination: str) -> str:
    """Generates specific booking URLs based on transport type"""
    query = urllib.parse.quote(destination)
    if transport_type.lower() == "flight":
        return f"https://www.skyscanner.co.in/transport/flights-to/{query}"
    elif transport_type.lower() == "train":
        # Redirects to MakeMyTrip Train Search Interface
        return f"https://www.makemytrip.com/railways/"
    elif transport_type.lower() == "bus":
        # Redirects to RedBus Search Interface
        return f"https://www.redbus.in/search?toCityName={query}"
    return f"https://www.google.com/search?q=book+{transport_type}+to+{query}"

def get_hotel_redirect_url(hotel_name: str, destination: str) -> str:
    """Redirects to Booking.com direct search for that specific hotel"""
    query = urllib.parse.quote(f"{hotel_name} {destination}")
    return f"https://www.booking.com/searchresults.html?ss={query}"

def get_maps_redirect_url(place_name: str, destination: str) -> str:
    """Generates direct Google Maps Navigation link"""
    query = urllib.parse.quote(f"{place_name} {destination}")
    return f"https://www.google.com/maps/search/?api=1&query={query}"


def generate_travel_plan(destination: str, days: int, budget: int, people: int, user_query: str = "") -> TravelPlan:
    client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
    
    system_instruction = (
        "You are an elite AI Travel Agent. The user may provide custom filters or preferences. "
        "You must parse their intent and generate a complete travel plan tailored precisely to their budget. "
        "CRITICAL: Always analyze the budget and distance. Provide realistic transport alternatives (Flight, Train, or Bus) "
        "that comfortably fit the total budget. If budget is low, prioritize Train (Sleeper/3AC) or Bus options over flights. "
        "ALL text data inside the final JSON object MUST be in proper, professional English for UI rendering. "
        "Return ONLY the raw JSON matching the requested schema without any markdown formatting or code blocks."
    )
    
    prompt = f"""
    Generate a {days}-day trip plan to {destination} for {people} people with a total budget of ₹{budget}.
    Custom User Filter/Request: "{user_query}"
    
    Ensure the total budget breakdown strictly fits within or matches the budget of ₹{budget}. 
    Provide 2-3 realistic options in 'transport_options' mapping to Flight, Train, or Bus depending on what is smart for a ₹{budget} budget.
    
    Return clean JSON matching this exact structure:
    {{
      "destination": "{destination}",
      "days": {days},
      "budget_breakdown": {{ "transport": 0, "hotel": 0, "food": 0, "local_sightseeing": 0, "activities": 0, "total": 0 }},
      "transport_options": [
        {{ "transport_type": "Train", "option_type": "Cheapest", "operator_or_airline": "IRCTC (Sleeper Class)", "price": 800 }},
        {{ "transport_type": "Bus", "option_type": "Fastest", "operator_or_airline": "RedBus Volvos", "price": 1200 }}
      ],
      "hotels": [{{ "name": "Hotel Name", "rating": 4.5, "price_per_night": 2500, "amenities": ["WiFi"] }}],
      "food_recommendations": [{{ "name": "Restaurant Name", "food_type": "Veg", "rating": 4.5, "avg_cost_per_person": 300 }}],
      "itinerary": [{{ "day": 1, "activities": ["Activity 1"] }}]
    }}
    """
    
    chat_completion = client.chat.completions.create(
        messages=[
            {"role": "system", "content": system_instruction},
            {"role": "user", "content": prompt}
        ],
        model="llama-3.3-70b-versatile",
        response_format={"type": "json_object"},
        temperature=0.2
    )
    
    raw_json = chat_completion.choices[0].message.content
    return TravelPlan.model_validate_json(raw_json)