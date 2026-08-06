import streamlit as st

st.set_page_config(
    page_title="Settings",
    page_icon="⚙️",
    layout="wide"
)

st.title("⚙️ AXEL PRIME Settings")
st.caption("Configure your AI trading platform.")

st.divider()

st.subheader("🎨 Appearance")

theme = st.selectbox(
    "Theme",
    ["Dark", "Light", "System"]
)

notifications = st.toggle(
    "Enable Notifications",
    value=True
)

st.divider()

st.subheader("🤖 AI Settings")

ai_model = st.selectbox(
    "AI Model",
    [
        "GPT-5.5",
        "GPT-5.5 Mini"
    ]
)

st.text_input(
    "OpenAI API Key",
    type="password",
    placeholder="Paste your API key here"
)

st.divider()

st.subheader("📊 Trading Preferences")

default_strategy = st.selectbox(
    "Default Strategy",
    [
        "Support & Resistance",
        "SMC",
        "Price Action",
        "Mathematical Analysis"
    ]
)

default_risk = st.selectbox(
    "Risk Per Trade",
    [
        "0.5%",
        "1%",
        "2%"
    ]
)

if st.button("💾 Save Settings", use_container_width=True):
    st.success("Settings saved successfully!")
