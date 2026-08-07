import streamlit as st

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="AXEL PRIME AI Analyzer",
    page_icon="🧠",
    layout="wide"
)

# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("🧠 AXEL PRIME AI Analyzer")
st.caption("Professional chart analysis workspace")

st.divider()

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None

if "chart_uploaded" not in st.session_state:
    st.session_state.chart_uploaded = False

# --------------------------------------------------
# MAIN LAYOUT
# --------------------------------------------------

chart_col, settings_col = st.columns([2.2, 1])

# --------------------------------------------------
# CHART UPLOAD
# --------------------------------------------------

with chart_col:

    st.subheader("📤 Trading Chart")

    uploaded_file = st.file_uploader(
        "Upload your chart screenshot",
        type=["png", "jpg", "jpeg"],
        help="Upload a clear trading chart for analysis."
    )

    if uploaded_file is not None:

        st.session_state.chart_uploaded = True

        st.image(
            uploaded_file,
            caption="Uploaded Trading Chart",
            use_container_width=True
        )

    else:
        st.info(
            "Upload a chart screenshot to prepare an analysis."
        )

# --------------------------------------------------
# ANALYSIS SETTINGS
# --------------------------------------------------

with settings_col:

    st.subheader("⚙️ Analysis Settings")

    timeframe = st.selectbox(
        "Chart Timeframe",
        [
            "M15",
            "M30",
            "H1",
            "H4",
            "D1"
        ],
        index=0
    )

    strategy_mode = st.radio(
        "Strategy Mode",
        [
            "Single Strategy",
            "Double Strategy"
        ]
    )

    strategy_1 = st.selectbox(
        "Primary Strategy",
        [
            "Support & Resistance",
            "Smart Money Concepts (SMC)",
            "Price Action",
            "Mathematical Analysis",
            "Indicators"
        ]
    )

    if strategy_mode == "Double Strategy":

        strategy_2 = st.selectbox(
            "Confirmation Strategy",
            [
                "Support & Resistance",
                "Smart Money Concepts (SMC)",
                "Price Action",
                "Mathematical Analysis",
                "Indicators"
            ]
        )

    else:
        strategy_2 = None

st.divider()

# --------------------------------------------------
# ANALYSIS OPTIONS
# --------------------------------------------------

st.subheader("🔍 Analysis Components")

option1, option2, option3 = st.columns(3)

with option1:
    trend_analysis = st.checkbox(
        "📈 Trend Analysis",
        value=True
    )

    support_resistance = st.checkbox(
        "🧱 Support & Resistance",
        value=True
    )

with option2:
    price_action = st.checkbox(
        "🕯️ Price Action",
        value=True
    )

    market_structure = st.checkbox(
        "🏗️ Market Structure",
        value=True
    )

with option3:
    entry_setup = st.checkbox(
        "🎯 Entry Setup",
        value=True
    )

    risk_management = st.checkbox(
        "🛡️ Risk Management",
        value=True
    )

st.divider()

# --------------------------------------------------
# ANALYZE BUTTON
# --------------------------------------------------

st.subheader("🤖 AI Analysis")

if st.button(
    "🚀 Analyze Chart",
    use_container_width=True,
    type="primary"
):

    if uploaded_file is None:

        st.warning(
            "Please upload a trading chart before starting the analysis."
        )

    else:

        st.session_state.analysis_result = "ready"

        st.success(
            "Chart received successfully. The AI engine is ready for integration."
        )

# --------------------------------------------------
# RESULTS
# --------------------------------------------------

st.divider()

st.subheader("📊 Analysis Overview")

metric1, metric2, metric3, metric4 = st.columns(4)

metric1.metric(
    "Trend",
    "Waiting"
)

metric2.metric(
    "Confidence",
    "--"
)

metric3.metric(
    "Risk : Reward",
    "--"
)

metric4.metric(
    "Setup",
    "Waiting"
)

# --------------------------------------------------
# TRADE PLAN
# --------------------------------------------------

st.subheader("🎯 Trade Plan")

entry_col, sl_col, tp1_col, tp2_col = st.columns(4)

entry_col.metric(
    "Entry",
    "--"
)

sl_col.metric(
    "Stop Loss",
    "--"
)

tp1_col.metric(
    "TP1",
    "--"
)

tp2_col.metric(
    "TP2",
    "--"
)

# --------------------------------------------------
# ANALYSIS DETAILS
# --------------------------------------------------

st.subheader("📋 Analysis Report")

report_tabs = st.tabs(
    [
        "Market Structure",
        "Trade Setup",
        "Reasoning",
        "Risk"
    ]
)

with report_tabs[0]:

    st.info(
        "AI market-structure analysis will appear here."
    )

with report_tabs[1]:

    st.info(
        "AI entry, stop-loss and take-profit analysis will appear here."
    )

with report_tabs[2]:

    st.info(
        "The AI will explain the reasoning behind the setup here."
    )

with report_tabs[3]:

    st.info(
        "Risk-to-reward and trade-risk analysis will appear here."
    )

# --------------------------------------------------
# AI CHAT
# --------------------------------------------------

st.divider()

st.subheader("💬 Ask AXEL PRIME")

st.caption(
    "Ask follow-up questions about the uploaded chart once the AI engine is connected."
)

question = st.chat_input(
    "Ask AXEL PRIME about this chart..."
)

if question:

    st.chat_message("user").write(question)

    st.chat_message("assistant").write(
        "The AI engine is not connected yet. "
        "Once the API is connected, AXEL PRIME will answer questions about your chart."
    )
