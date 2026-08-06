import streamlit as st

st.set_page_config(
    page_title="Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 AXEL PRIME Dashboard")
st.caption("Performance overview of your trading account.")

st.divider()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Trades", "0")
col2.metric("Win Rate", "0%")
col3.metric("Profit", "$0.00")
col4.metric("Drawdown", "0%")

st.divider()

st.subheader("📈 Performance")

st.info("Performance charts will appear here after trades are recorded.")

st.subheader("🎯 Strategy Performance")

strategy = st.selectbox(
    "Select Strategy",
    [
        "Support & Resistance",
        "SMC",
        "Price Action",
        "Mathematical Analysis",
        "Indicators"
    ]
)

st.write(f"Current Strategy: **{strategy}**")

st.subheader("📝 Recent Trades")

st.write("No trades recorded yet.")
