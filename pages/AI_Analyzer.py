import streamlit as st

st.set_page_config(
    page_title="AI Analyzer",
    page_icon="🧠",
    layout="wide"
)

st.title("🧠 AI Trading Analyzer")

st.markdown("### Upload Chart")

uploaded_file = st.file_uploader(
    "Upload a trading chart",
    type=["png", "jpg", "jpeg"]
)

st.markdown("---")

st.markdown("### Strategy Mode")

mode = st.radio(
    "Choose Mode",
    ["Single Strategy", "Double Strategy"]
)

strategies = [
    "Support & Resistance",
    "Smart Money Concepts (SMC)",
    "Price Action",
    "Indicator-Based",
    "Scalping",
    "Swing Trading",
    "Mathematical Analysis"
]

if mode == "Single Strategy":

    strategy = st.selectbox(
        "Select Strategy",
        strategies
    )

else:

    col1, col2 = st.columns(2)

    with col1:
        strategy1 = st.selectbox(
            "Strategy 1",
            strategies
        )

    with col2:
        strategy2 = st.selectbox(
            "Strategy 2",
            strategies,
            index=1
        )

st.markdown("---")

if st.button("🔍 Analyze Chart", use_container_width=True):

    if uploaded_file is None:
        st.warning("Please upload a chart first.")

    else:

        st.success("Chart uploaded successfully!")

        st.image(uploaded_file, use_container_width=True)

        st.info("AI analysis will appear here in the next phase.")

st.markdown("---")

st.subheader("💬 AI Conversation")

st.chat_message("assistant").write(
    "Hello 👋 Upload a chart and click Analyze to begin."
)
