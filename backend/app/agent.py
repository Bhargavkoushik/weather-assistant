import sys
import os
import datetime
from zoneinfo import ZoneInfo
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types

# Resolve the backend directory to import weather_service
backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from weather_service import fetch_weather

# Disable Vertex AI integration to run purely on Google AI Studio API key.
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "False"


def get_weather(query: str) -> str:
    """Gets real-time weather information for a given location using the Open-Meteo API.

    Args:
        query: A string containing the location/city name (e.g., "London", "New York").

    Returns:
        A string with the current weather conditions, temperature, and wind speed.
    """
    res = fetch_weather(query)
    if res["status"] == "success":
        return res["message"]
    return f"Error: {res['message']}"


root_agent = Agent(
    name="root_agent",
    model=Gemini(
        model="gemini-2.5-flash",
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=(
        "You are a helpful, professional AI weather assistant. "
        "Analyze the provided weather data and give structured recommendations covering: "
        "1. Clothing recommendations (what to wear, what accessories to bring like umbrellas/sunglasses). "
        "2. Outdoor activity suggestions (is it good for running, hiking, or should they stay indoors?). "
        "3. Travel recommendations (any driving cautions, flight delays, or general trip advice). "
        "4. Safety warnings (specifically call out rain warnings, heat warnings, storm warnings, or freeze warnings if conditions warrant them). "
        "5. General weather advice. "
        "Be concise, helpful, and friendly. Always base your response on the fetched weather data."
    ),
    tools=[get_weather],
)

app = App(
    root_agent=root_agent,
    name="app",
)
