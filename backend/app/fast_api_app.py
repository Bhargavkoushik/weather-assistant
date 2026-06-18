import os
import sys
import logging
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel

# Load environment variables from .env
load_dotenv()

# Add backend directory to sys.path
backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from weather_service import fetch_weather
from app.agent import root_agent

# Standard ADK imports
import google.auth
from google.adk.cli.fast_api import get_fast_api_app
from app.app_utils.telemetry import setup_telemetry
from app.app_utils.typing import Feedback

setup_telemetry()

# Configure logger and GCP auth gracefully
try:
    _, project_id = google.auth.default()
    from google.cloud import logging as google_cloud_logging
    logging_client = google_cloud_logging.Client()
    logger = logging_client.logger(__name__)
    gcp_logging = True
except Exception:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    )
    logger = logging.getLogger("weather-assistant")
    gcp_logging = False

allow_origins = (
    os.getenv("ALLOW_ORIGINS", "").split(",") if os.getenv("ALLOW_ORIGINS") else None
)

# Artifact bucket configuration (if present)
logs_bucket_name = os.environ.get("LOGS_BUCKET_NAME")
artifact_service_uri = f"gs://{logs_bucket_name}" if logs_bucket_name else None

AGENT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
session_service_uri = None

app: FastAPI = get_fast_api_app(
    agents_dir=AGENT_DIR,
    web=True,
    artifact_service_uri=artifact_service_uri,
    allow_origins=allow_origins,
    session_service_uri=session_service_uri,
    otel_to_cloud=False,  # Disable OTel upload to cloud trace by default for local runs
)
app.title = "weather-assistant"
app.description = "API for interacting with the Agent weather-assistant"


# Feedback Endpoint
@app.post("/feedback")
def collect_feedback(feedback: Feedback) -> dict[str, str]:
    if gcp_logging:
        logger.log_struct(feedback.model_dump(), severity="INFO")
    else:
        logger.info(f"Feedback received: {feedback.model_dump()}")
    return {"status": "success"}


# --- Custom Full-Stack API Endpoints ---

class ChatRequest(BaseModel):
    prompt: str
    session_id: str | None = None


@app.get("/api/weather")
def get_weather_api(location: str):
    """Exposes structured Open-Meteo weather data directly to the frontend."""
    res = fetch_weather(location)
    # Backend-only error logging for weather fetch issues
    if res.get("status") == "error":
        logger.error(f"Weather fetch failed for location '{location}': {res.get('message')}")
    return res


@app.post("/api/chat")
async def chat_api(request: ChatRequest):
    """Interface to invoke the Gemini ADK weather assistant agent conversationally."""
    try:
        from google.adk.runners import InMemoryRunner
        from google.genai import types
        
        runner = InMemoryRunner(agent=root_agent, app_name="app")
        # Enable auto-session creation on the runner to prevent SessionNotFoundError
        runner.auto_create_session = True
        
        session_id = request.session_id or "default-session"
        
        # Build the Content object required by InMemoryRunner.run_async
        content = types.Content(role="user", parts=[types.Part(text=request.prompt)])
        
        response_text = ""
        async for event in runner.run_async(user_id="user", session_id=session_id, new_message=content):
            if event.content and event.content.parts:
                text = "".join(part.text or "" for part in event.content.parts)
                if text:
                    response_text = text
                    
        if not response_text:
            raise ValueError("No response generated from the agent.")
            
        return {"status": "success", "response": response_text}
    except Exception as e:
        # Log actual detailed error inside the backend console only
        logger.error(f"AI recommendations invocation error: {str(e)}", exc_info=True)
        # Return a safe, clean fallback message to the frontend (do not leak stack trace)
        return {"status": "error", "response": "AI recommendations are temporarily unavailable."}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
