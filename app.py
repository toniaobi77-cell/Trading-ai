import streamlit as st
from utils.styles import apply_theme
import base64

# ----------------------------
# PAGE CONFIG
# ----------------------------
st.set_page_config(
    page_title="AXEL PRIME",
    page_icon="🐉",
    layout="wide",
)
apply_theme()
# ---------------------------
# BACKGROUND FUNCTION
# ----------------------------
def set_background(image_file):
    with open(image_file, "rb") as img:
        encoded = base64.b64encode(img.read()).decode()

    st.markdown(
        f"""
        <style>

        .stApp {{
            background-image: url("data:image/png;base64,{encoded}");
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            background-attachment: fixed;
        }}

        section[data-testid="stSidebar"] {{
            background: rgba(0,0,0,0.75);
        }}

        div[data-testid="stMetric"] {{
            background: rgba(15,20,30,0.65);
            border-radius:15px;
            padding:15px;
        }}

        </style>
        """,
        unsafe_allow_html=True,
    )

# Load Background
set_background("assets/backgrounds/dragon_background.png")

# ----------------------------
# SIDEBAR
# ----------------------------

st.sidebar.image("assets/logo.png", use_container_width=True)

st.sidebar.title("AXEL PRIME")

page = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Home",
        "🧠 AI Analyzer",
        "🤖 Trading Bot",
        "📒 Journal",
        "📊 Dashboard",
        "⚙️ Settings",
    ],
)

st.sidebar.markdown("---")
st.sidebar.success("🟢 AI Engine Online")
st.sidebar.error("🔴 Trading Bot OFF")

# ----------------------------
# HOME PAGE
# ----------------------------

if page == "🏠 Home":

    st.title("🐉 AXEL PRIME")

    st.subheader("Private AI Trading Workstation")

    st.markdown("---")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("AI Status", "ONLINE")

    with col2:
        st.metric("Trading Bot", "OFF")

    with col3:
        st.metric("Today's Trades", "0")

    st.markdown("---")

    st.info("""
Welcome to **AXEL PRIME**

Your private AI-powered trading workstation.

Use the sidebar to access:

• 🧠 AI Analyzer

• 🤖 Trading Bot

• 📒 Journal

• 📊 Dashboard

• ⚙️ Settings
""")

elif page == "🧠 AI Analyzer":
    st.switch_page("pages/AI_Analyzer.py")

elif page == "🤖 Trading Bot":
    st.switch_page("pages/Trading_Bot.py")

elif page == "📒 Journal":
    st.switch_page("pages/Journal.py")

elif page == "📊 Dashboard":
    st.switch_page("pages/Dashboard.py")

elif page == "⚙️ Settings":
    st.switch_page("pages/Settings.py")
