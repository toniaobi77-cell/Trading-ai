import streamlit as st

st.set_page_config(
    page_title="Trading Journal",
    page_icon="📒",
    layout="wide"
)

st.title("📒 AXEL PRIME Trading Journal")
st.caption("Record and review every trade.")

st.divider()

with st.form("journal_form"):

    pair = st.text_input("Currency Pair", placeholder="EUR/USD")

    trade_type = st.selectbox(
        "Trade Type",
        ["Buy", "Sell"]
    )

    result = st.selectbox(
        "Result",
        ["Win", "Loss", "Break Even"]
    )

    strategy = st.selectbox(
        "Strategy Used",
        [
            "Support & Resistance",
            "SMC",
            "Price Action",
            "Mathematical Analysis",
            "Indicators"
        ]
    )

    notes = st.text_area(
        "Trade Notes",
        placeholder="Why did you enter this trade?"
    )

    screenshot = st.file_uploader(
        "Upload Trade Screenshot",
        type=["png", "jpg", "jpeg"]
    )

    submitted = st.form_submit_button("💾 Save Trade")

if submitted:
    st.success("Trade saved successfully!")

st.divider()

st.subheader("📊 Journal Summary")

col1, col2, col3 = st.columns(3)

col1.metric("Trades", "0")
col2.metric("Wins", "0")
col3.metric("Win Rate", "0%")
