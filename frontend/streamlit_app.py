import streamlit as st
import requests
import os
from dotenv import load_dotenv

load_dotenv()

# App Configuration
st.set_page_config(
    page_title="AI Weather Assistant",
    page_icon="🌦️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Backend URL configuration
BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")

# Premium Dark CSS Styling
st.markdown("""
<style>
    .main {
        background-color: #0d0f14;
        color: #f0f2f6;
        font-family: 'Inter', sans-serif;
    }
    .hero-container {
        padding: 2.5rem 1rem;
        background: linear-gradient(135deg, rgba(0, 198, 255, 0.1), rgba(0, 114, 255, 0.1));
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 20px;
        margin-bottom: 2rem;
        text-align: center;
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.2);
        backdrop-filter: blur(5px);
    }
    .hero-title {
        font-size: 3rem;
        font-weight: 800;
        background: linear-gradient(to right, #00c6ff, #0072ff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .hero-subtitle {
        font-size: 1.2rem;
        color: #a0aec0;
    }
    .stButton>button {
        background: linear-gradient(135deg, #00c6ff, #0072ff);
        color: white;
        border: none;
        padding: 0.6rem 2.5rem;
        border-radius: 12px;
        font-weight: bold;
        font-size: 1rem;
        transition: transform 0.2s, box-shadow 0.2s;
        width: 100%;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(0, 198, 255, 0.3);
    }
    .weather-card-header {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.03), rgba(255, 255, 255, 0.01));
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 20px;
        padding: 2.5rem;
        margin-top: 1rem;
        box-shadow: 0 10px 40px rgba(0, 0, 0, 0.4);
    }
    .main-temp-display {
        font-size: 5.5rem;
        font-weight: 800;
        color: #ffffff;
        line-height: 1;
        margin-right: 1.5rem;
    }
    .condition-icon {
        font-size: 5rem;
    }
    .feels-like {
        font-size: 1.2rem;
        color: #a0aec0;
        margin-top: 0.5rem;
    }
    .grid-container {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
        gap: 1.5rem;
        margin-top: 2.5rem;
    }
    .grid-item {
        background: rgba(255, 255, 255, 0.02);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 15px;
        padding: 1.2rem;
        text-align: center;
        transition: background-color 0.2s;
    }
    .grid-item:hover {
        background: rgba(255, 255, 255, 0.04);
    }
    .item-label {
        font-size: 0.8rem;
        color: #718096;
        text-transform: uppercase;
        letter-spacing: 1.2px;
        margin-bottom: 0.4rem;
    }
    .item-value {
        font-size: 1.4rem;
        font-weight: 700;
        color: #e2e8f0;
    }
    .ai-advice-panel {
        background: rgba(0, 198, 255, 0.06);
        border-left: 6px solid #00c6ff;
        padding: 1.5rem;
        border-radius: 12px;
        margin-top: 2rem;
        box-shadow: 0 5px 15px rgba(0, 198, 255, 0.05);
    }
    .ai-advice-header {
        font-weight: 800;
        font-size: 1.2rem;
        color: #00c6ff;
        margin-bottom: 0.8rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# Hero Section
st.markdown("""
<div class="hero-container">
    <div class="hero-title">🌦️ AI Weather Assistant</div>
    <div class="hero-subtitle">Real-time weather insights powered by Gemini ADK and Open-Meteo</div>
</div>
""", unsafe_allow_html=True)

# Layout Columns (Main Panel and AI Sidebar panel)
col_main, col_chat = st.columns([1.8, 1.2])

with col_main:
    # City Search Box
    st.subheader("🔍 Location Search")
    search_col1, search_col2 = st.columns([3, 1])
    
    with search_col1:
        city = st.text_input(
            "Enter location name:",
            placeholder="e.g. New York, Tokyo, London...",
            label_visibility="collapsed"
        )
    with search_col2:
        get_weather_btn = st.button("Get Weather")

    # Fetch and Render Weather Dashboard
    if get_weather_btn or city:
        if not city:
            st.warning("Please specify a city or location.")
        else:
            with st.spinner(f"Querying weather database for '{city}'..."):
                try:
                    response = requests.get(f"{BACKEND_URL}/api/weather", params={"location": city}, timeout=10)
                    
                    if response.status_code == 200:
                        data = response.json()
                        
                        if data.get("status") == "success":
                            # Weather Dashboard Container
                            st.markdown('<div class="weather-card-header">', unsafe_allow_html=True)
                            
                            # Row 1: Location & Large Temp/Condition
                            t_col1, t_col2 = st.columns([2, 1])
                            with t_col1:
                                st.markdown(f"#### CURRENT WEATHER IN")
                                st.markdown(f"## **{data['location']}**")
                                
                                # Main temp layout
                                st.markdown(
                                    f'<div style="display: flex; align-items: center; margin-top: 1rem;">'
                                    f'  <div class="main-temp-display">{data["temperature"]}°C</div>'
                                    f'  <div>'
                                    f'    <div style="font-size: 1.8rem; font-weight: 700;">{data["condition"]}</div>'
                                    f'    <div class="feels-like">Feels Like: <b>{data["feels_like"]}°C</b></div>'
                                    f'  </div>'
                                    f'</div>',
                                    unsafe_allow_html=True
                                )
                            with t_col2:
                                st.markdown(
                                    f'<div style="display: flex; justify-content: center; align-items: center; height: 100%;">'
                                    f'  <div class="condition-icon">{data["icon"]}</div>'
                                    f'</div>',
                                    unsafe_allow_html=True
                                )
                            
                            # Row 2: Responsive Grid of Metrics
                            st.markdown("""
                            <div class="grid-container">
                                <div class="grid-item">
                                    <div class="item-label">💧 Humidity</div>
                                    <div class="item-value">{}%</div>
                                </div>
                                <div class="grid-item">
                                    <div class="item-label">💨 Wind Speed</div>
                                    <div class="item-value">{} km/h</div>
                                </div>
                                <div class="grid-item">
                                    <div class="item-label">🎈 Pressure</div>
                                    <div class="item-value">{} hPa</div>
                                </div>
                                <div class="grid-item">
                                    <div class="item-label">🌅 Sunrise</div>
                                    <div class="item-value">{}</div>
                                </div>
                                <div class="grid-item">
                                    <div class="item-label">🌇 Sunset</div>
                                    <div class="item-value">{}</div>
                                </div>
                            </div>
                            """.format(
                                data["humidity"],
                                data["wind_speed"],
                                int(data["pressure"]) if data["pressure"] else "--",
                                data["sunrise"],
                                data["sunset"]
                            ), unsafe_allow_html=True)
                            
                            st.markdown('</div>', unsafe_allow_html=True)
                            
                            # Row 3: Automated AI Weather Advice
                            with st.spinner("Analyzing weather and preparing recommendations..."):
                                try:
                                    chat_response = requests.post(
                                        f"{BACKEND_URL}/api/chat",
                                        json={"prompt": (
                                            f"Prepare recommendations based on this weather condition data: {data['message']}. "
                                            "Ensure you specifically outline clothing recommendations, outdoor activity suggestions, "
                                            "travel cautions, and heat/rain warnings if any."
                                        )},
                                        timeout=15
                                    )
                                    if chat_response.status_code == 200:
                                        res_data = chat_response.json()
                                        advice = res_data.get("response", "AI recommendations are temporarily unavailable.")
                                        if res_data.get("status") == "error":
                                            # Friendly error message in case backend caught error
                                            st.markdown(f"""
                                            <div class="ai-advice-panel">
                                                <div class="ai-advice-header">⚠️ Service Alert</div>
                                                <div style="color: #cbd5e0;">{advice}</div>
                                            </div>
                                            """, unsafe_allow_html=True)
                                        else:
                                            # Successful AI advice
                                            st.markdown(f"""
                                            <div class="ai-advice-panel">
                                                <div class="ai-advice-header">🤖 AI Weather Analysis & Recommendations</div>
                                                <div style="color: #cbd5e0; line-height: 1.6;">{advice}</div>
                                            </div>
                                            """, unsafe_allow_html=True)
                                    else:
                                        st.markdown(f"""
                                        <div class="ai-advice-panel">
                                            <div class="ai-advice-header">⚠️ Service Alert</div>
                                            <div style="color: #cbd5e0;">AI recommendations are temporarily unavailable.</div>
                                        </div>
                                        """, unsafe_allow_html=True)
                                except Exception:
                                    # Fallback without printing raw stack traces to the user
                                    st.markdown(f"""
                                    <div class="ai-advice-panel">
                                        <div class="ai-advice-header">⚠️ Service Alert</div>
                                        <div style="color: #cbd5e0;">AI recommendations are temporarily unavailable.</div>
                                    </div>
                                    """, unsafe_allow_html=True)
                        else:
                            st.error(f"Weather retrieval failed: {data.get('message')}")
                    else:
                        st.error(f"Weather service responded with error status code: {response.status_code}. Is backend running?")
                except Exception as e:
                    # Clean error display (no raw stacktrace shown to user)
                    st.error("Unable to connect to the weather service backend. Please ensure the backend server is running and try again.")

with col_chat:
    st.subheader("💬 Weather Assistant Chat")
    st.markdown("Ask the AI helper about clothing, travel, alerts, or packing recommendations.")
    
    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display chat logs
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Chat input
    if prompt := st.chat_input("Should I bring a jacket for London tomorrow?"):
        # User turn
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Assistant turn
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            with st.spinner("AI is thinking..."):
                try:
                    response = requests.post(
                        f"{BACKEND_URL}/api/chat",
                        json={"prompt": prompt},
                        timeout=15
                    )
                    if response.status_code == 200:
                        res_data = response.json()
                        full_response = res_data.get("response", "AI recommendations are temporarily unavailable.")
                        
                        if res_data.get("status") == "error":
                            message_placeholder.markdown(f"⚠️ {full_response}")
                        else:
                            message_placeholder.markdown(full_response)
                            # Save response to history only if it succeeded
                            st.session_state.messages.append({"role": "assistant", "content": full_response})
                    else:
                        message_placeholder.markdown("⚠️ AI recommendations are temporarily unavailable.")
                except Exception:
                    message_placeholder.markdown("⚠️ AI recommendations are temporarily unavailable.")
