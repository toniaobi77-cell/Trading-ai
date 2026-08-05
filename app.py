import streamlit as st
import base64
import sqlite3
import pandas as pd
from PIL import Image
import io
import datetime
import json

# -------------------------------------------------------------------
# 1. Page Config & Custom Terminal CSS Theme
# -------------------------------------------------------------------
st.set_page_config(
    page_title="Axel F AI Trader — Terminal",
    page_icon="🐉",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Premium Dragon Trading Terminal Theme
st.markdown("""
<style>
    /* Global Colors & Background */
    .stApp {
        background-color: #0A0A0A;
        color: #FFFFFF;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Neon Glow Accent Text */
    .cyan-text { color: #00E5FF; font-weight: bold; }
    .blue-text { color: #0099FF; font-weight: bold; }
    
    /* Dragon Hero Styling for Home Page */
    .dragon-hero {
        position: relative;
        background: radial-gradient(circle at center, rgba(0, 229, 255, 0.15) 0%, rgba(10, 10, 10, 0.95) 75%),
                    url('https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?auto=format&fit=crop&w=1200&q=80');
        background-size: cover;
        background-position: center;
        border: 1px solid rgba(0, 229, 255, 0.3);
        box-shadow: 0 0 25px rgba(0, 229, 255, 0.2);
        border-radius: 16px;
        padding: 40px;
        margin-bottom: 25px;
        animation: fadeIn 1s ease-in-out;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    /* Terminal Glass Cards */
    .terminal-card {
        background: #1A1A1A;
        border: 1px solid rgba(0, 229, 255, 0.2);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 15px;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.5);
        transition: all 0.3s ease;
    }
    .terminal-card:hover {
        border-color: #00E5FF;
        box-shadow: 0 0 15px rgba(0, 229, 255, 0.3);
    }
    
    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: #121212;
        border-right: 1px solid rgba(0, 229, 255, 0.2);
    }
    
    /* Buttons */
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        height: 3em;
        background: linear-gradient(135deg, #0099FF 0%, #00E5FF 100%);
        color: #0A0A0A;
        font-weight: bold;
        border: none;
        box-shadow: 0 0 10px rgba(0, 229, 255, 0.3);
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 0 20px rgba(0, 229, 255, 0.6);
        color: #0A0A0A;
    }
    
    /* Metrics */
    div[data-testid="stMetricValue"] {
        color: #00E5FF !important;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# -------------------------------------------------------------------
# 2. Session State Initialization & Password Protection Gate
# -------------------------------------------------------------------
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False
if "current_page" not in st.session_state:
    st.session_state["current_page"] = "Home"
if "selected_model_persona" not in st.session_state:
    st.session_state["selected_model_persona"] = "Master Analyst"
if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = []
if "temperature" not in st.session_state:
    st.session_state["temperature"] = 0.4
if "max_tokens" not in st.session_state:
    st.session_state["max_tokens"] = 1200

GROUP_PASSWORD = "TRADING_GROUP_2026"

def check_password():
    if not st.session_state["authenticated"]:
        st.markdown("<br><br>", unsafe_allow_html=True)
        col1, col2, col3 = st.columns([1, 1.5, 1])
        with col2:
            st.markdown("""
                <div class='terminal-card' style='text-align: center;'>
                    <h1 style='color: #00E5FF;'>🐉 Axel F AI Trader</h1>
                    <p style='color: #AAAAAA;'>Enter password to access the VIP AI Terminal</p>
                </div>
            """, unsafe_allow_html=True)
            user_input = st.text_input("Access Key", type="password", key="pass_input")
            if st.button("Unlock Terminal"):
                if user_input == GROUP_PASSWORD:
                    st.session_state["authenticated"] = True
                    st.rerun()
                else:
                    st.error("Invalid password key.")
        return False
    return True

if not check_password():
    st.stop()

# -------------------------------------------------------------------
# 3. Enhanced Database Engine (SQLite Journal)
# -------------------------------------------------------------------
DB_FILE = "trade_journal.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS journal (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            symbol TEXT,
            action TEXT,
            entry_price REAL,
            exit_price REAL,
            stop_loss REAL,
            take_profit REAL,
            pnl REAL,
            rrr REAL,
            notes TEXT,
            strategy TEXT
        )
    ''')
    conn.commit()
    conn.close()

def save_trade(symbol, action, entry, exit_p, sl, tp, pnl, rrr, notes, strategy):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute('''
        INSERT INTO journal (timestamp, symbol, action, entry_price, exit_price, stop_loss, take_profit, pnl, rrr, notes, strategy)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (timestamp, symbol, action, entry, exit_p, sl, tp, pnl, rrr, notes, strategy))
    conn.commit()
    conn.close()

def fetch_journal():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("SELECT * FROM journal ORDER BY id DESC", conn)
    conn.close()
    return df

def delete_trade(trade_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("DELETE FROM journal WHERE id = ?", (trade_id,))
    conn.commit()
    conn.close()

init_db()

# -------------------------------------------------------------------
# 4. Multi-Model AI API Handlers
# -------------------------------------------------------------------
def get_system_prompt(persona, strategy, timeframe, rrr):
    base_rules = f"Target Risk-to-Reward Ratio: 1:{rrr}. Horizon: {timeframe}."
    
    if persona == "Master Analyst":
        return f"""Act as the Master Analyst for Axel F AI Trader. Combine Technical Analysis, Smart Money Concepts (SMC), and Mathematical Volatility Rules.
        {base_rules}
        Output structure:
        - 📊 Full Market Analysis
        - 🎯 Entry Zone, Stop Loss, Take Profit 1 & 2
        - ⚖️ Risk-to-Reward Ratio
        - 📈 Confluence & Confidence Score (0-100%)
        - 💡 Detailed Trade Logic & Invalidation"""
        
    elif persona == "Technical Analyst":
        return f"""Act as the Lead Technical Analyst. Focus on Trend, S/R, Market Structure, Breakouts, Retests, and Candlestick Patterns.
        {base_rules}
        Provide Trend Direction, Key Support/Resistance Zones, Pattern Breakdown, Entry, SL, TP, and RRR."""
        
    elif persona == "Smart Money Concepts Expert":
        return f"""Act as an ICT/SMC Specialist. Focus on Liquidity Sweeps, Order Blocks (OB), Fair Value Gaps (FVG), Break of Structure (BOS), Change of Character (CHoCH), and Premium/Discount zones.
        {base_rules}
        Provide Institutional Flow Analysis, Order Block Entries, SL, TP, and Liquidity Targets."""
        
    else: # Mathematical Analysis
        return f"""Act as a Quantitative Mathematical Trading Analyst. Focus on Fibonacci Retracements/Extensions, ATR Volatility, Position Size Calculations, Statistical Trend Strength, and Confluence Scoring.
        {base_rules}
        Provide Exact Mathematical Targets, ATR Volatility Metrics, Position Sizing, and Confidence Scores."""

def analyze_vision_chart(image_bytes, provider, api_key, model_name, persona, strategy, timeframe, rrr):
    system_prompt = get_system_prompt(persona, strategy, timeframe, rrr)
    
    if provider == "Google Gemini":
        import google.generativeai as genai
        genai.configure(api_key=api_key.strip())
        img = Image.open(io.BytesIO(image_bytes))
        
        candidates = [model_name, "gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash"]
        last_err = None
        for m in candidates:
            try:
                model = genai.GenerativeModel(m)
                res = model.generate_content([system_prompt, img])
                return res.text
            except Exception as e:
                last_err = e
                continue
        raise last_err

    elif provider == "OpenAI":
        from openai import OpenAI
        client = OpenAI(api_key=api_key.strip())
        base64_img = base64.b64encode(image_bytes).decode('utf-8')
        res = client.chat.completions.create(
            model=model_name,
            messages=[{
                "role": "user",
                "content": [
                    {"type": "text", "text": system_prompt},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_img}"}}
                ]
            }],
            max_tokens=st.session_state["max_tokens"],
            temperature=st.session_state["temperature"]
        )
        return res.choices[0].message.content

    else: # Anthropic
        import anthropic
        client = anthropic.Anthropic(api_key=api_key.strip())
        base64_img = base64.b64encode(image_bytes).decode('utf-8')
        res = client.messages.create(
            model=model_name,
            max_tokens=st.session_state["max_tokens"],
            messages=[{
                "role": "user",
                "content": [
                    {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64_img}},
                    {"type": "text", "text": system_prompt}
                ]
            }]
        )
        return res.content[0].text

# -------------------------------------------------------------------
# 5. Sidebar Navigation & Global Controls
# -------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 🐉 Axel F AI Trader")
    st.caption("VIP Terminal v3.0")
    st.divider()
    
    # Page Navigation Buttons
    pages = ["Home", "AI Chat", "AI Models", "Chart Analysis", "Trade Journal", "Settings", "About"]
    for p in pages:
        if st.button(f"📌 {p}", key=f"nav_{p}"):
            st.session_state["current_page"] = p
            st.rerun()
            
    st.divider()
    
    # Quick API Key Configuration
    st.markdown("### 🔑 API & Model Setup")
    provider = st.selectbox("AI Provider", ["Google Gemini", "OpenAI", "Anthropic"])
    
    if provider == "Google Gemini":
        model_name = st.selectbox("Model", ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-pro"])
        api_key = st.text_input("Gemini Key", type="password", key="gemini_key")
    elif provider == "OpenAI":
        model_name = st.selectbox("Model", ["gpt-4o", "gpt-4o-mini"])
        api_key = st.text_input("OpenAI Key", type="password", key="openai_key")
    else:
        model_name = st.selectbox("Model", ["claude-3-5-sonnet-20241022", "claude-3-haiku-20240307"])
        api_key = st.text_input("Anthropic Key", type="password", key="anthropic_key")
        
    st.divider()
    if st.button("🔒 Lock Terminal"):
        st.session_state["authenticated"] = False
        st.rerun()

# -------------------------------------------------------------------
# 6. Page Renderers
# -------------------------------------------------------------------
current_p = st.session_state["current_page"]

# ==================== PAGE: HOME ====================
if current_p == "Home":
    st.markdown("""
        <div class='dragon-hero'>
            <h1 style='color: #00E5FF; font-size: 2.8em; margin-bottom: 5px;'>🐉 Axel F AI Trader Terminal</h1>
            <p style='color: #FFFFFF; font-size: 1.2em;'>Intelligence. Precision. Strength. Confidence.</p>
            <p style='color: #0099FF;'>Status: <span style='color: #00E5FF;'>● ONLINE</span> | Selected Model: <b>{}</b></p>
        </div>
    """.format(st.session_state["selected_model_persona"]), unsafe_allow_html=True)
    
    st.markdown("### ⚡ Quick Terminal Actions")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        if st.button("💬 Launch AI Chat"):
            st.session_state["current_page"] = "AI Chat"
            st.rerun()
    with c2:
        if st.button("📈 Analyze Chart"):
            st.session_state["current_page"] = "Chart Analysis"
            st.rerun()
    with c3:
        if st.button("📓 Trade Journal"):
            st.session_state["current_page"] = "Trade Journal"
            st.rerun()
    with c4:
        if st.button("🧠 AI Specialist Models"):
            st.session_state["current_page"] = "AI Models"
            st.rerun()
            
    st.divider()
    st.markdown("### 💬 Recent Conversation Summary")
    if st.session_state["chat_history"]:
        for chat in st.session_state["chat_history"][-3:]:
            st.markdown(f"**{chat['role'].capitalize()}:** {chat['content'][:120]}...")
    else:
        st.info("No active conversation history. Start a new chat session from the sidebar!")

# ==================== PAGE: AI MODELS ====================
elif current_p == "AI Models":
    st.title("🧠 Specialist AI Models")
    st.write("Select a specialized AI model persona for your market queries.")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
            <div class='terminal-card'>
                <h3 style='color:#00E5FF;'>👑 Master Analyst</h3>
                <p>Combines Technical Analysis, SMC/ICT, and Mathematical Rules into a full actionable market breakdown.</p>
            </div>
        """, unsafe_allow_html=True)
        if st.button("Activate Master Analyst", key="mod_master"):
            st.session_state["selected_model_persona"] = "Master Analyst"
            st.success("Activated Master Analyst!")

        st.markdown("""
            <div class='terminal-card'>
                <h3 style='color:#00E5FF;'>🏛️ Smart Money Concepts Expert</h3>
                <p>Specializes in Order Blocks, Fair Value Gaps, Liquidity Sweeps, CHoCH, BOS, and Institutional Flow.</p>
            </div>
        """, unsafe_allow_html=True)
        if st.button("Activate SMC Expert", key="mod_smc"):
            st.session_state["selected_model_persona"] = "Smart Money Concepts Expert"
            st.success("Activated SMC Expert!")

    with col2:
        st.markdown("""
            <div class='terminal-card'>
                <h3 style='color:#00E5FF;'>📈 Technical Analyst</h3>
                <p>Focuses on Trend Direction, Support/Resistance Zones, Breakouts, Retests, and Chart Patterns.</p>
            </div>
        """, unsafe_allow_html=True)
        if st.button("Activate Technical Analyst", key="mod_ta"):
            st.session_state["selected_model_persona"] = "Technical Analyst"
            st.success("Activated Technical Analyst!")

        st.markdown("""
            <div class='terminal-card'>
                <h3 style='color:#00E5FF;'>📐 Mathematical Analyst</h3>
                <p>Focuses on Fibonacci Extensions, ATR Volatility, Position Sizing, and Confluence Scores.</p>
            </div>
        """, unsafe_allow_html=True)
        if st.button("Activate Mathematical Analyst", key="mod_math"):
            st.session_state["selected_model_persona"] = "Mathematical Analysis"
            st.success("Activated Mathematical Analyst!")

# ==================== PAGE: AI CHAT ====================
elif current_p == "AI Chat":
    st.title(f"💬 AI Chat — Active Model: {st.session_state['selected_model_persona']}")
    
    col_a, col_b, col_c = st.columns([1, 1, 1])
    with col_a:
        if st.button("🗑️ Clear Conversation"):
            st.session_state["chat_history"] = []
            st.rerun()
    with col_b:
        chat_json = json.dumps(st.session_state["chat_history"], indent=2)
        st.download_button("📥 Download Chat JSON", data=chat_json, file_name="chat_history.json", mime="application/json")
        
    st.divider()
    
    for msg in st.session_state["chat_history"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            
    user_prompt = st.chat_input("Ask Axel F AI Trader anything about markets, strategies, or trade setups...")
    if user_prompt:
        st.session_state["chat_history"].append({"role": "user", "content": user_prompt})
        with st.chat_message("user"):
            st.markdown(user_prompt)
            
        with st.chat_message("assistant"):
            if not api_key:
                st.error("Please enter your API Key in the sidebar.")
            else:
                with st.spinner("Axel F AI is calculating analysis..."):
                    try:
                        sys_p = get_system_prompt(st.session_state["selected_model_persona"], "General Market", "Any Timeframe", 2.0)
                        full_prompt = f"{sys_p}\n\nUser Query: {user_prompt}"
                        
                        if provider == "Google Gemini":
                            import google.generativeai as genai
                            genai.configure(api_key=api_key.strip())
                            model = genai.GenerativeModel("gemini-2.5-flash")
                            res = model.generate_content(full_prompt).text
                        elif provider == "OpenAI":
                            from openai import OpenAI
                            client = OpenAI(api_key=api_key.strip())
                            res = client.chat.completions.create(model=model_name, messages=[{"role": "user", "content": full_prompt}]).choices[0].message.content
                        else:
                            import anthropic
                            client = anthropic.Anthropic(api_key=api_key.strip())
                            res = client.messages.create(model=model_name, max_tokens=1000, messages=[{"role": "user", "content": full_prompt}]).content[0].text
                            
                        st.markdown(res)
                        st.session_state["chat_history"].append({"role": "assistant", "content": res})
                    except Exception as e:
                        st.error(f"Error generating AI response: {str(e)}")

# ==================== PAGE: CHART ANALYSIS ====================
elif current_p == "Chart Analysis":
    st.title("📊 Vision Chart Analysis Terminal")
    
    col1, col2 = st.columns([1, 1.2], gap="large")
    with col1:
        st.subheader("1. Upload Chart Screenshot")
        uploaded_file = st.file_uploader("Upload chart image...", type=["png", "jpg", "jpeg", "webp"])
        
        strategy_sel = st.selectbox("Trading Strategy", ["Smart Money Concepts (SMC / ICT)", "Classic Price Action", "Indicator-Based", "Scalping Setup"])
        timeframe_sel = st.selectbox("Timeframe", ["Scalp (1m - 5m)", "Day Trade (15m - 1H)", "Swing Trade (4H - Daily)"])
        rrr_sel = st.slider("Target Risk-to-Reward", 1.0, 5.0, 2.0, step=0.5)
        
        image_bytes = None
        if uploaded_file is not None:
            image_bytes = uploaded_file.getvalue()
            st.image(Image.open(io.BytesIO(image_bytes)), caption="Uploaded Chart", use_container_width=True)
            
        analyze_btn = st.button("🔍 Generate AI Analysis Report")

    with col2:
        st.subheader("2. AI Analysis Report Card")
        if analyze_btn:
            if not api_key:
              
