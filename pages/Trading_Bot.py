import streamlit as st

st.set_page_config(
    page_title="Trading Bot",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AXEL PRIME Trading Bot")
st.caption("Configure and monitor your automated trading bot.")

st.divider()

col1, col2 = st.columns(2)

with col1:
    bot_status = st.toggle("Enable Trading Bot")
    demo_mode = st.toggle("Demo Mode", value=True)

with col2:
    risk = st.selectbox(
        "Risk Per Trade",
        ["0.5%", "1%", "2%", "3%"]
    )

    strategy = st.selectbox(
        "Trading Strategy",
        [
            "Support & Resistance",
            "SMC",
            "Price Action",
            "Mathematical Analysis"
        ]
    )

st.divider()

st.metric("Bot Status", "ON" if bot_status else "OFF")
st.metric("Trades Today", "0")
st.metric("Win Rate", "0%")

if st.button("🚀 Save Configuration", use_container_width=True):
    st.success("Trading bot settings saved.")
