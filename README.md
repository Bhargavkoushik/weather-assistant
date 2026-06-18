# 🌦️ AI Weather Assistant

A highly polished, responsive full-stack weather application powered by the **Gemini ADK Agent** and the free **Open-Meteo API**. This project delivers detailed, real-time weather metrics paired with smart, context-aware AI advisories on clothing, travel, outdoor activities, and safety alerts.

---

## 🏗️ Architecture

```mermaid
graph TD
    User([User]) -->|Interacts via browser| Frontend[Streamlit Frontend]
    Frontend -->|HTTP GET /api/weather| Backend[FastAPI Backend]
    Frontend -->|HTTP POST /api/chat| Backend[FastAPI Backend]
    Backend -->|Geocoding & Weather Forecast Queries| OpenMeteo[Open-Meteo API]
    Backend -->|ADK Runner - run_async| LLM[Gemini 2.5 Flash via Google AI Studio]
```

---

## 📂 Folder Structure

```text
weather-assistant/
│
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── agent.py            # Gemini ADK agent & weather tool registration
│   │   ├── fast_api_app.py     # FastAPI application exposing custom endpoints
│   │   └── app_utils/          # Telemetry and typing configurations
│   ├── weather_service.py      # Core weather & geocoding logic (Open-Meteo)
│   ├── requirements.txt        # Backend dependencies
│   └── .env                    # Environment key file (contains GEMINI_API_KEY)
│
├── frontend/
│   ├── streamlit_app.py        # Streamlit dashboard & Chatbot UI
│   ├── components/             # Custom components placeholder
│   ├── assets/                 # Custom styling/images placeholder
│   └── requirements.txt        # Frontend dependencies
│
├── README.md                   # Application documentation
├── .gitignore
└── Dockerfile                  # Production container configuration
```

---

## ✨ Features

- **Detailed Weather Metrics**: Real-time tracking of Temperature, Feels Like Temperature, Humidity, Pressure, Wind Speed, Sunrise, and Sunset.
- **WMO Condition Decoding**: Translates numeric WMO weather codes into descriptive conditions with high-resolution emoji icons.
- **Gemini ADK Agent**: A custom AI agent initialized with weather-advisory guidelines that provides clothing recommendations, outdoor activity scores, and road/travel delays.
- **Safety Warnings**: Automatic identification and alerting for rain, extreme heat, freeze risk, or storm conditions.
- **Robust Error Isolation**: Sanitizes exceptions, logging them strictly in the backend. Front-facing users are shown friendly alert cards ("AI recommendations are temporarily unavailable") rather than stack traces.

---

## 🚀 Setup & Run Instructions

### Prerequisites
- Python 3.11+
- [uv](https://docs.astral.sh/uv/) (recommended for speed) or `pip`
- A Google AI Studio **Gemini API Key**

---

### Step 1: Configure the Backend

1. Navigate to the `backend/` directory:
   ```bash
   cd backend
   ```
2. Install the backend dependencies:
   ```bash
   uv pip install -r requirements.txt
   ```
3. Set your developer API key inside the `.env` file (this is automatically parsed by `dotenv`):
   ```text
   GEMINI_API_KEY=your-api-key-here
   ```
4. Start the FastAPI server:
   ```bash
   uv run uvicorn app.fast_api_app:app --host 127.0.0.1 --port 8000
   ```

The backend server will run at: `http://127.0.0.1:8000`

---

### Step 2: Configure the Frontend

1. Open a new terminal window and navigate to the `frontend/` directory:
   ```bash
   cd frontend
   ```
2. Install the frontend dependencies:
   ```bash
   uv pip install -r requirements.txt
   ```
3. Start the Streamlit application:
   ```bash
   uv run streamlit run streamlit_app.py
   ```

The frontend application will launch in your browser at: `http://localhost:8501`

---

## 📸 Screenshots Section

*Coming soon! The dashboard renders a custom grid of widgets displaying weather metrics, paired with an interactive sidebar chat interface.*

---

## 🔮 Future Enhancements

- **7-Day Weather Forecasting**: Introduce daily forecast trends and temperature line graphs on the main dashboard panel.
- **User-Centric Settings**: Allow toggling between Metric (°C, km/h) and Imperial (°F, mph) unit systems.
- **Visual Alert Overlays**: Highlight active emergency weather bulletins using prominent red banners and warnings.
- **Location History/Caching**: Cache recently searched cities locally to speed up retrieval and reduce API traffic.
