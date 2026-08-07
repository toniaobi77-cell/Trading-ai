import streamlit as st
from google import genai
from PIL import Image

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="AXEL PRIME AI Analyzer",
    page_icon="🧠",
    layout="wide"
)

st.title("🧠 AXEL PRIME AI Analyzer")
st.caption("Gemini-powered chart learning and technical analysis")

st.divider()

# --------------------------------------------------
# GEMINI CLIENT
# --------------------------------------------------

try:
    api_key = st.secrets["GEMINI_API_KEY"]
    client = genai.Client(api_key=api_key)
    gemini_ready = True
except Exception:
    client = None
    gemini_ready = False

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "analysis" not in st.session_state:
    st.session_state.analysis = None

# --------------------------------------------------
# CHART + SETTINGS
# --------------------------------------------------

chart_col, settings_col = st.columns([2.2, 1])

with chart_col:

    st.subheader("📤 Trading Chart")

    uploaded_file = st.file_uploader(
        "Upload a chart screenshot",
        type=["png", "jpg", "jpeg"]
    )

    if uploaded_file:

        image = Image.open(uploaded_file)

        st.image(
            image,
            caption="Uploaded Chart",
            use_container_width=True
        )

with settings_col:

    st.subheader("⚙️ Analysis Settings")

    timeframe = st.selectbox(
        "Timeframe",
        ["M15", "M30", "H1", "H4", "D1"]
    )

    strategy = st.selectbox(
        "Analysis Method",
        [
            "Support & Resistance",
            "Smart Money Concepts (SMC)",
            "Price Action",
            "Mathematical Analysis",
            "Indicators"
        ]
    )

st.divider()

# --------------------------------------------------
# ANALYSIS OPTIONS
# --------------------------------------------------

st.subheader("🔍 Analysis Components")

col1, col2, col3 = st.columns(3)

with col1:
    trend = st.checkbox(
        "📈 Trend / Direction",
        value=True
    )

    support_resistance = st.checkbox(
        "🧱 Support & Resistance",
        value=True
    )

with col2:
    candlesticks = st.checkbox(
        "🕯️ Candlestick Patterns",
        value=True
    )

    structure = st.checkbox(
        "🏗️ Market Structure",
        value=True
    )

with col3:
    mathematics = st.checkbox(
        "🧮 Mathematical Analysis",
        value=True
    )

    explanations = st.checkbox(
        "📚 Educational Explanation",
        value=True
    )

st.divider()

# --------------------------------------------------
# GEMINI ANALYSIS
# --------------------------------------------------

st.subheader("🤖 Gemini Analysis")

if st.button(
    "🔎 Analyze Chart",
    type="primary",
    use_container_width=True
):

    if not gemini_ready:

        st.error(
            "Gemini is not connected. Check your GEMINI_API_KEY "
            "in Streamlit Secrets."
        )

    elif uploaded_file is None:

        st.warning(
            "Please upload a chart screenshot first."
        )

    else:

        with st.spinner("AXEL PRIME is analyzing the chart..."):

            try:

                image = Image.open(uploaded_file)

                prompt = f"""
You are AXEL PRIME, an educational technical-analysis assistant.

Analyze the uploaded trading chart as a visual learning exercise.

Timeframe: {timeframe}
Analysis method: {strategy}

Focus on the following:

Trend/direction: {trend}
Support and resistance: {support_resistance}
Candlestick patterns: {candlesticks}
Market structure: {structure}
Mathematical observations: {mathematics}
Educational explanations: {explanations}

Provide a structured response containing:

1. Chart overview
2. Trend observations
3. Visible support and resistance
4. Market-structure observations
5. Candlestick observations
6. Mathematical observations where applicable
7. Explanation of the selected analysis method
8. Important uncertainties or limitations in the chart

Do not invent prices or information that cannot be clearly observed
in the uploaded image.

This is educational chart analysis, not personalized financial advice.
"""

                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=[
                        prompt,
                        image
                    ]
                )

                st.session_state.analysis = response.text

            except Exception as e:

                st.error(
                    f"Gemini analysis failed: {str(e)}"
                )

# --------------------------------------------------
# RESULTS
# --------------------------------------------------

if st.session_state.analysis:

    st.divider()

    st.subheader("📋 AXEL PRIME Analysis")

    st.markdown(
        st.session_state.analysis
    )

else:

    st.info(
        "Upload a chart and select **Analyze Chart** "
        "to begin."
    )

# --------------------------------------------------
# CHAT
# --------------------------------------------------

st.divider()

st.subheader("💬 Ask AXEL PRIME")

question = st.chat_input(
    "Ask a question about the chart..."
)

if question:

    st.chat_message("user").write(question)

    if not gemini_ready:

        st.chat_message("assistant").write(
            "Gemini is not connected. Check your Streamlit Secrets."
        )

    elif uploaded_file is None:

        st.chat_message("assistant").write(
            "Please upload a chart first."
        )

    else:

        with st.spinner("Thinking..."):

            try:

                image = Image.open(uploaded_file)

                chat_prompt = f"""
You are AXEL PRIME, an educational technical-analysis assistant.

Answer this question about the uploaded chart:

{question}

Use only information that can reasonably be observed
from the chart.

Explain the reasoning clearly and mention uncertainty
when the image does not provide enough information.

Do not provide personalized financial instructions.
"""

                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=[
                        chat_prompt,
                        image
                    ]
                )

                st.chat_message("assistant").write(
                    response.text
                )

            except Exception as e:

                st.chat_message("assistant").error(
                    f"Gemini error: {str(e)}"
    )
        
