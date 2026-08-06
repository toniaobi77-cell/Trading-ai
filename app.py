import streamlit as st

# ---------------------------
# Page Configuration
# ---------------------------
st.set_page_config(
    page_title="AXEL PRIME",
    page_icon="🐉",
    layout="wide",
)

# ---------------------------
# Sidebar
# ---------------------------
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

# ---------------------------
# Home
# ---------------------------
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

    st.write("### Welcome")

    st.info(
        """
Welcome to **AXEL PRIME**.

Your private AI-powered trading workstation.

Use the sidebar to access:

- 🧠 AI Analyzer
- 🤖 Trading Bot
- 📒 Journal
- 📊 Dashboard
- ⚙️ Settings
"""
    )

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
