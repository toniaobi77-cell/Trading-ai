import streamlit as st

st.set_page_config(
    page_title="AI Analyzer",
    page_icon="🧠",
    layout="wide"
)

st.title("🧠 AXEL PRIME AI Analyzer")
st.caption("Upload a chart and prepare it for AI analysis.")

st.divider()

left, right = st.columns([2, 1])

with left:
    st.subheader("📤 Upload Trading Chart")

    uploaded_file = st.file_uploader(
        "Upload a chart image",
        type=["png", "jpg", "jpeg"]
    )

    if uploaded_file is not None:
        st.image(
            uploaded_file,
            caption="Uploaded Chart",
            use_container_width=True
        )

with right:
    st.subheader("⚙️ Analysis Settings")

    strategy_mode = st.radio(
        "Strategy Mode",
        [
            "Single Strategy",
            "Double Strategy"
        ]
    )

    strategy = st.selectbox(
        "Trading Strategy",
        [
            "Support & Resistance",
            "Smart Money Concepts (SMC)",
            "Price Action",
            "Mathematical Analysis",
            "Indicators",
            "Scalping"
        ]
    )

    timeframe = st.selectbox(
        "Timeframe",
        [
            "M1",
            "M5",
            "M15",
            "M30",
            "H1",
            "H4",
            "D1"
        ]
    )

st.divider()

st.subheader("🤖 AI Analysis")

if st.button("🚀 Analyze Chart", use_container_width=True):
    st.info("AI integration coming soon...")

st.divider()

metric1, metric2, metric3 = st.columns(3)

metric1.metric("Confidence", "-- %")
metric2.metric("Trend", "--")
metric3.metric("Risk : Reward", "--")

st.subheader("📋 Analysis Result")

st.text_area(
    "Trade Explanation",
    value="Upload a chart and click 'Analyze Chart' to view the AI analysis.",
    height=200
  )
