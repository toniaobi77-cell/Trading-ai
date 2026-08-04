import streamlit as st
import base64
import sqlite3
import pandas as pd
from PIL import Image
import io
import datetime

# -------------------------------------------------------------------
# 1. Page Config & Dark Theme
# -------------------------------------------------------------------
st.set_page_config(
    page_title="Axel F AI trader",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    <style>
    .stButton>button { width: 100%; border-radius: 8px; height: 3em; background-color: #2563eb; color: white; font-weight: bold; }
    .stDownloadButton>button { width: 100%; border-radius: 8px; height: 3em; }
    </style>
""", unsafe_allow_html=True)

# -------------------------------------------------------------------
# 2. Group Password Protection Gate
# -------------------------------------------------------------------
GROUP_PASSWORD = "TRADING_GROUP_2026"  # 👈 You can change your password here

def check_password():
    if "authenticated" not in st.session_state:
        st.session_state["authenticated"] = False

    if not st.session_state["authenticated"]:
        st.title("🔒 Axel F AI trader")
        st.write("Please enter your private access password to proceed.")
        
        col_pwd, _ = st.columns([1, 2])
        with col_pwd:
            user_input = st.text_input("Access Password", type="password")
            if st.button("Unlock Copilot"):
                if user_input == GROUP_PASSWORD:
                    st.session_state["authenticated"] = True
                    st.rerun()
                else:
                    st.error("Incorrect password.")
        return False
    return True

if not check_password():
    st.stop()

# -------------------------------------------------------------------
# 3. Database Functions (SQLite Journal)
# -------------------------------------------------------------------
DB_FILE = "trade_journal.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS journal (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            provider TEXT,
            model TEXT,
            strategy TEXT,
            timeframe TEXT,
            analysis TEXT
        )
    ''')
    conn.commit()
    conn.close()

def save_to_journal(provider, model, strategy, timeframe, analysis):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute('''
        INSERT INTO journal (timestamp, provider, model, strategy, timeframe, analysis)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (timestamp, provider, model, strategy, timeframe, analysis))
    conn.commit()
    conn.close()

def fetch_journal():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("SELECT id, timestamp, provider, model, strategy, timeframe, analysis FROM journal ORDER BY id DESC", conn)
    conn.close()
    return df

def delete_journal_entry(entry_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("DELETE FROM journal WHERE id = ?", (entry_id,))
    conn.commit()
    conn.close()

init_db()

# -------------------------------------------------------------------
# 4. Smart Vision AI Handlers
# -------------------------------------------------------------------
def analyze_with_openai(image_bytes, api_key, model_name, system_prompt):
    from openai import OpenAI
    client = OpenAI(api_key=api_key.strip())
    base64_img = base64.b64encode(image_bytes).decode('utf-8')
    response = client.chat.completions.create(
        model=model_name,
        messages=[{
            "role": "user",
            "content": [
                {"type": "text", "text": system_prompt},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_img}"}}
            ]
        }],
        max_tokens=1000
    )
    return response.choices[0].message.content

def analyze_with_anthropic(image_bytes, api_key, model_name, system_prompt):
    import anthropic
    client = anthropic.Anthropic(api_key=api_key.strip())
    base64_img = base64.b64encode(image_bytes).decode('utf-8')
    response = client.messages.create(
        model=model_name,
        max_tokens=1000,
        messages=[{
            "role": "user",
            "content": [
                {
                    "type": "image",
                    "source": {"type": "base64", "media_type": "image/jpeg", "data": base64_img}
                },
                {"type": "text", "text": system_prompt}
            ]
        }]
    )
    return response.content[0].text

def analyze_with_gemini(image_bytes, api_key, model_name, system_prompt):
    import google.generativeai as genai
    genai.configure(api_key=api_key.strip())
    
    img = Image.open(io.BytesIO(image_bytes))
    
    clean_model = model_name.replace("-latest", "")
    candidates = [clean_model, "gemini-1.5-flash", "gemini-1.5-pro", "gemini-2.0-flash"]
    
    # Query Google's active models list dynamically
    try:
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                name = m.name.replace("models/", "")
                if name not in candidates:
                    candidates.append(name)
    except Exception:
        pass

    last_err = None
    for m in candidates:
        try:
            model = genai.GenerativeModel(m)
            response = model.generate_content([system_prompt, img])
            return response.text
        except Exception as e:
            last_err = e
            continue
            
    raise last_err

# -------------------------------------------------------------------
# 5. Sidebar Controls
# -------------------------------------------------------------------
with st.sidebar:
    st.title("⚙️ Axel F Controls")
    
    provider = st.selectbox("AI Provider", ["Google Gemini", "OpenAI", "Anthropic"])
    
    if provider == "Google Gemini":
        model_name = st.selectbox("Model", ["gemini-1.5-flash", "gemini-1.5-pro", "gemini-2.0-flash"])
        api_key = st.text_input("Google Gemini API Key", type="password")
    elif provider == "OpenAI":
        model_name = st.selectbox("Model", ["gpt-4o", "gpt-4o-mini"])
        api_key = st.text_input("OpenAI API Key", type="password")
    else:
        model_name = st.selectbox("Model", ["claude-3-5-sonnet-20241022", "claude-3-haiku-20240307"])
        api_key = st.text_input("Anthropic API Key", type="password")
        
    st.divider()
    
    strategy = st.selectbox(
        "Trading Framework",
        [
            "Smart Money Concepts (SMC / ICT)",
            "Classic Price Action (Support/Resistance)",
            "Indicator-Based (RSI / MACD / MAs)",
            "Scalping Setup (Short Timeframe)"
        ]
    )
    
    timeframe = st.selectbox("Timeframe Context", ["Scalp (1m - 5m)", "Day Trade (15m - 1H)", "Swing Trade (4H - Daily)"])
    risk_reward = st.slider("Target Risk:Reward Ratio", 1.0, 5.0, 2.0, step=0.5)
    
    st.divider()
    if st.button("🔒 Logout"):
        st.session_state["authenticated"] = False
        st.rerun()

# -------------------------------------------------------------------
# 6. Main App Content
# -------------------------------------------------------------------
tab1, tab2 = st.tabs(["🔍 New Chart Analysis", "📓 Trade Journal"])

with tab1:
    st.title("⚡ Axel F AI trader")
    col1, col2 = st.columns([1, 1.2], gap="large")

    with col1:
        st.subheader("1. Drop / Upload Screenshot")
        uploaded_file = st.file_uploader("Choose a chart screenshot...", type=["png", "jpg", "jpeg", "webp"])
        
        image_bytes = None
        if uploaded_file is not None:
            image_bytes = uploaded_file.getvalue()
            image = Image.open(io.BytesIO(image_bytes))
            st.image(image, caption="Uploaded Chart", use_container_width=True)

        analyze_btn = st.button("🔍 Analyze Chart")

    with col2:
        st.subheader("2. AI Analysis & Signals")
        
        if analyze_btn:
            if not api_key:
                st.error(f"Please enter your {provider} API Key in the sidebar.")
            elif image_bytes is None:
                st.error("Please upload a chart screenshot first.")
            else:
                system_prompt = f"""
                Act as Axel F AI trader, an expert quantitative technical analyst. Analyze the provided chart image using the **{strategy}** strategy for a **{timeframe}** horizon.
                Target Risk-to-Reward Ratio: 1:{risk_reward}.
                
                Provide Markdown output with:
                ### 📌 1. Executive Summary & Bias
                * Asset/Ticker & Timeframe (if visible)
                * Overall Bias: [BULLISH / BEARISH / NEUTRAL]
                * Confidence Score: [0-100%]
                
                ### 🏗️ 2. Market Structure & Levels
                * Trend & Pattern Identified
                * Key Support / Demand Levels
                * Key Resistance / Supply / Liquidity Levels
                
                ### 🎯 3. Actionable Trade Setup
                * Entry Price / Zone
                * Stop Loss (SL) & Reason
                * Take Profit 1 & Take Profit 2
                * Estimated Risk/Reward
                
                ### ⚠️ 4. Key Invalidation Risk
                * What signal invalidates this setup?
                """
                
                with st.spinner(f"Axel F AI is analyzing chart via {provider}..."):
                    try:
                        if provider == "OpenAI":
                            result = analyze_with_openai(image_bytes, api_key, model_name, system_prompt)
                        elif provider == "Anthropic":
                            result = analyze_with_anthropic(image_bytes, api_key, model_name, system_prompt)
                        else:
                            result = analyze_with_gemini(image_bytes, api_key, model_name, system_prompt)
                            
                        st.success("Analysis Complete!")
                        st.markdown(result)
                        
                        save_to_journal(provider, model_name, strategy, timeframe, result)
                        st.toast("Saved to Axel F Trade Journal! 📓", icon="✅")
                        
                    except Exception as e:
                        st.error(f"Error during vision analysis: {str(e)}")

with tab2:
    st.title("📓 Axel F Trade Journal & Setup History")
    df_journal = fetch_journal()
    
    if df_journal.empty:
        st.info("No saved setups yet. Analyze a chart to start building the journal.")
    else:
        csv = df_journal.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Export Journal to CSV",
            data=csv,
            file_name="axel_f_trade_journal.csv",
            mime="text/csv",
        )
        st.divider()
        for idx, row in df_journal.iterrows():
            with st.expander(f"📅 {row['timestamp']} | {row['strategy']} ({row['timeframe']}) — Provider: {row['provider']}"):
                col_info, col_del = st.columns([0.85, 0.15])
                with col_info:
                    st.caption(f"**Model:** {row['model']} | **Entry ID:** #{row['id']}")
                with col_del:
                    if st.button("❌ Delete", key=f"del_{row['id']}"):
                        delete_journal_entry(row['id'])
                        st.rerun()
                st.markdown(row['analysis'])
