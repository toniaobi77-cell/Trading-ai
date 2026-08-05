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
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Custom Background in Session State
if "custom_bg_b64" not in st.session_state:
    st.session_state["custom_bg_b64"] = None
if "bg_opacity" not in st.session_state:
    st.session_state["bg_opacity"] = 0.25

# Generate Dynamic Custom Background CSS
custom_bg_css = ""
if st.session_state["custom_bg_b64"]:
    op = st.session_state["bg_opacity"]
    custom_bg_css = f"""
    .stApp {{
        background: linear-gradient(rgba(10, 10, 10, {1 - op}), rgba(10, 10, 10, {1 - op})),
                    url("data:image/png;base64,{st.session_state['custom_bg_b64']}");
        background-size: cover !important;
        background-position: center !important;
        background-attachment: fixed !important;
    }}
    .dragon-hero {{
        background: linear-gradient(circle at center, rgba(0, 229, 255, 0.25) 0%, rgba(10, 10, 10, 0.85) 80%),
                    url("data:image/png;base64,{st.session_state['custom_bg_b64']}");
        background-size: cover !important;
        background-position: center !important;
    }}
    """

st.markdown(f"""
<style>
    .stApp {{
        background-color: #0A0A0A;
        color: #FFFFFF;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }}
    {custom_bg_css}
    .cyan-text {{ color: #00E5FF; font-weight: bold; }}
    .blue-text {{ color: #0099FF; font-weight: bold; }}
    .dragon-hero {{
        position: relative;
        border: 1px solid rgba(0, 229, 255, 0.4);
        box-shadow: 0 0 25px rgba(0, 229, 255, 0.25);
        border-radius: 16px;
        padding: 35px;
        margin-bottom: 20px;
    }}
    .terminal-card {{
        background: rgba(26, 26, 26, 0.85);
        border: 1px solid rgba(0, 229, 255, 0.2);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 15px;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.5);
        backdrop-filter: blur(10px);
    }}
    section[data-testid="stSidebar"] {{
        background-color: #121212;
        border-right: 1px solid rgba(0, 229, 255, 0.2);
    }}
    .stButton>button {{
        width: 100%;
        border-radius: 8px;
        height: 3em;
        background: linear-gradient(135deg, #0099FF 0%, #00E5FF 100%);
        color: #0A0A0A;
        font-weight: bold;
        border: none;
    }}
    div[data-testid="stMetricValue"] {{ color: #00E5FF !important; }}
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
                    <h1 style='color: #00E5FF;'>⚡ Axel F AI Trader</h1>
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
# 3. Database Engine (SQLite Journal)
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
# 4. Smart Vision AI Handlers
# -------------------------------------------------------------------
def get_system_prompt(persona, strategy, timeframe, rrr):
    base_rules = f"Target Risk-to-Reward Ratio: 1:{rrr}. Horizon: {timeframe}."
    
    if persona == "Master Analyst":
        return f"Act as Master Analyst for Axel F AI Trader. Combine Technical, SMC, and Math rules. {base_rules}"
    elif persona == "Technical Analyst":
        return f"Act as Lead Technical Analyst. Focus on Trend, S/R, Breakouts, and Candlestick Patterns. {base_rules}"
    elif persona == "Smart Money Concepts Expert":
        return f"Act as SMC/ICT Specialist. Focus on Order Blocks, FVG, Liquidity Sweeps, CHoCH, and BOS. {base_rules}"
    else:
        return f"Act as Quantitative Math Analyst. Focus on Fibonacci, ATR Volatility, and Position Sizing. {base_rules}"

def analyze_vision_chart(image_bytes, provider, api_key, model_name, persona, strategy, timeframe, rrr):
    system_prompt = get_system_prompt(persona, strategy, timeframe, rrr)
    
    if provider == "Google Gemini":
        import google.generativeai as genai
        genai.configure(api_key=api_key.strip())
        img = Image.open(io.BytesIO(image_bytes))
        
        clean_model = model_name.replace("-latest", "")
        candidates = [clean_model, "gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash"]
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

    else:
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
# 5. Sidebar Navigation
# -------------------------------------------------------------------
with st.sidebar:
    st.markdown("## ⚡ Axel F AI Trader")
    st.caption("VIP Terminal v3.0")
    st.divider()
    
    pages = ["Home", "AI Chat", "AI Models", "Chart Analysis", "Trade Journal", "Settings", "About"]
    for p in pages:
        if st.button(f"📌 {p}", key=f"nav_{p}"):
            st.session_state["current_page"] = p
            st.rerun()
            
    st.divider()
    
    provider = st.selectbox("AI Provider", ["Google Gemini", "OpenAI", "Anthropic"])
    
    if provider == "Google Gemini":
        model_name = st.selectbox("Model", ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-pro"])
        api_key = st.text_input("Gemini Key", type="password", key="gemini_key")
    elif provider == "OpenAI":
        model_name = st.selectbox("Model", ["gpt-5.6-luna", "gpt-5.6-terra", "gpt-5.6-sol"])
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

# --- HOME ---
if current_p == "Home":
    st.markdown(f"""
        <div class='dragon-hero'>
            <h1 style='color: #00E5FF; font-size: 2.5em;'>⚡ Axel F AI Trader Terminal</h1>
            <p style='color: #FFFFFF; font-size: 1.1em;'>Intelligence. Precision. Strength. Confidence.</p>
            <p style='color: #0099FF;'>Status: <span style='color: #00E5FF;'>● ONLINE</span> | Model: <b>{st.session_state['selected_model_persona']}</b></p>
        </div>
    """, unsafe_allow_html=True)
    
    # Custom Background Upload Section right on Home Page
    with st.expander("🖼️ Customize Website Background / Gallery Upload"):
        bg_file = st.file_uploader("Upload background image from gallery...", type=["png", "jpg", "jpeg", "webp"], key="home_bg")
        if bg_file is not None:
            st.session_state["custom_bg_b64"] = base64.b64encode(bg_file.getvalue()).decode()
            st.success("Custom gallery background applied!")
            st.rerun()
            
        st.session_state["bg_opacity"] = st.slider("Background Image Visibility/Opacity", 0.05, 0.80, st.session_state["bg_opacity"], step=0.05)
        
        if st.session_state["custom_bg_b64"] is not None:
            if st.button("🗑️ Reset to Default Dark Theme"):
                st.session_state["custom_bg_b64"] = None
                st.rerun()
                
    st.markdown("### ⚡ Quick Actions")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        if st.button("💬 AI Chat"):
            st.session_state["current_page"] = "AI Chat"
            st.rerun()
    with c2:
        if st.button("📈 Chart Analysis"):
            st.session_state["current_page"] = "Chart Analysis"
            st.rerun()
    with c3:
        if st.button("📓 Trade Journal"):
            st.session_state["current_page"] = "Trade Journal"
            st.rerun()
    with c4:
        if st.button("🧠 AI Models"):
            st.session_state["current_page"] = "AI Models"
            st.rerun()

# --- AI MODELS ---
elif current_p == "AI Models":
    st.title("🧠 Specialist AI Models")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("<div class='terminal-card'><h3 style='color:#00E5FF;'>👑 Master Analyst</h3><p>Combines Technical, SMC, and Math rules.</p></div>", unsafe_allow_html=True)
        if st.button("Activate Master Analyst", key="mod_m"):
            st.session_state["selected_model_persona"] = "Master Analyst"
            st.success("Master Analyst Active!")

        st.markdown("<div class='terminal-card'><h3 style='color:#00E5FF;'>🏛️ SMC Expert</h3><p>Specializes in Order Blocks, FVG, CHoCH, and BOS.</p></div>", unsafe_allow_html=True)
        if st.button("Activate SMC Expert", key="mod_s"):
            st.session_state["selected_model_persona"] = "Smart Money Concepts Expert"
            st.success("SMC Expert Active!")

    with col2:
        st.markdown("<div class='terminal-card'><h3 style='color:#00E5FF;'>📈 Technical Analyst</h3><p>Focuses on Trend, S/R, Breakouts, and Patterns.</p></div>", unsafe_allow_html=True)
        if st.button("Activate Technical Analyst", key="mod_t"):
            st.session_state["selected_model_persona"] = "Technical Analyst"
            st.success("Technical Analyst Active!")

        st.markdown("<div class='terminal-card'><h3 style='color:#00E5FF;'>📐 Mathematical Analyst</h3><p>Focuses on Fibonacci, ATR Volatility, and Position Sizing.</p></div>", unsafe_allow_html=True)
        if st.button("Activate Math Analyst", key="mod_math"):
            st.session_state["selected_model_persona"] = "Mathematical Analysis"
            st.success("Math Analyst Active!")

# --- AI CHAT ---
elif current_p == "AI Chat":
    st.title(f"💬 AI Chat — Active: {st.session_state['selected_model_persona']}")
    if st.button("🗑️ Clear Chat"):
        st.session_state["chat_history"] = []
        st.rerun()
        
    for msg in st.session_state["chat_history"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            
    prompt = st.chat_input("Ask Axel F AI Trader anything...")
    if prompt:
        st.session_state["chat_history"].append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            if not api_key:
                st.error("Please enter API Key in sidebar.")
            else:
                with st.spinner("Axel F AI is thinking..."):
                    try:
                        sys_p = get_system_prompt(st.session_state["selected_model_persona"], "General", "Any", 2.0)
                        full_p = f"{sys_p}\n\nQuery: {prompt}"
                        if provider == "Google Gemini":
                            import google.generativeai as genai
                            genai.configure(api_key=api_key.strip())
                            res = genai.GenerativeModel("gemini-2.5-flash").generate_content(full_p).text
                        elif provider == "OpenAI":
                            from openai import OpenAI
                            res = OpenAI(api_key=api_key.strip()).chat.completions.create(model=model_name, messages=[{"role": "user", "content": full_p}]).choices[0].message.content
                        else:
                            import anthropic
                            res = anthropic.Anthropic(api_key=api_key.strip()).messages.create(model=model_name, max_tokens=1000, messages=[{"role": "user", "content": full_p}]).content[0].text
                        st.markdown(res)
                        st.session_state["chat_history"].append({"role": "assistant", "content": res})
                    except Exception as e:
                        st.error(f"Chat Error: {str(e)}")

# --- CHART ANALYSIS ---
elif current_p == "Chart Analysis":
    st.title("📊 Vision Chart Analysis Terminal")
    c1, c2 = st.columns([1, 1.2])
    with c1:
        st.subheader("1. Upload Screenshot")
        uploaded_file = st.file_uploader("Upload chart...", type=["png", "jpg", "jpeg", "webp"])
        strat_sel = st.selectbox("Strategy", ["SMC/ICT", "Classic Price Action", "Indicator-Based", "Scalping"])
        tf_sel = st.selectbox("Timeframe", ["Scalp (1m-5m)", "Day Trade (15m-1H)", "Swing (4H-Daily)"])
        rrr_sel = st.slider("Target RRR", 1.0, 5.0, 2.0, step=0.5)
        
        img_bytes = None
        if uploaded_file is not None:
            img_bytes = uploaded_file.getvalue()
            st.image(Image.open(io.BytesIO(img_bytes)), use_container_width=True)
            
        analyze_btn = st.button("🔍 Generate AI Analysis Report")

    with c2:
        st.subheader("2. AI Analysis Report Card")
        if analyze_btn:
            if not api_key:
                st.error("Please enter API Key in sidebar.")
            elif img_bytes is None:
                st.error("Please upload a chart first.")
            else:
                with st.spinner("Analyzing chart structure..."):
                    try:
                        report = analyze_vision_chart(img_bytes, provider, api_key, model_name, st.session_state["selected_model_persona"], strat_sel, tf_sel, rrr_sel)
                        st.success("Analysis Complete!")
                        st.markdown(report)
                    except Exception as e:
                        st.error(f"Analysis error: {str(e)}")

# --- TRADE JOURNAL ---
elif current_p == "Trade Journal":
    st.title("📓 Trade Journal & Analytics")
    df = fetch_journal()
    if not df.empty:
        tot = len(df)
        wins = len(df[df['pnl'] > 0])
        wr = (wins / tot * 100) if tot > 0 else 0
        pnl_sum = df['pnl'].sum()
        m1, m2, m3 = st.columns(3)
        m1.metric("Total Trades", tot)
        m2.metric("Win Rate", f"{wr:.1f}%")
        m3.metric("Total PnL ($)", f"${pnl_sum:,.2f}")
        st.divider()
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No logged trades yet.")

# --- SETTINGS ---
elif current_p == "Settings":
    st.title("⚙️ Terminal Settings")
    st.subheader("🖼️ Custom Background Styling")
    bg_file_settings = st.file_uploader("Upload custom background image from gallery...", type=["png", "jpg", "jpeg", "webp"], key="settings_bg")
    if bg_file_settings is not None:
        st.session_state["custom_bg_b64"] = base64.b64encode(bg_file_settings.getvalue()).decode()
        st.success("New gallery background saved!")
        st.rerun()
        
    st.session_state["bg_opacity"] = st.slider("Background Image Opacity", 0.05, 0.80, st.session_state["bg_opacity"], step=0.05)
    
    if st.session_state["custom_bg_b64"] is not None:
        if st.button("🗑️ Clear Background"):
            st.session_state["custom_bg_b64"] = None
            st.rerun()
            
    st.divider()
    st.subheader("🤖 AI Generation Controls")
    st.session_state["temperature"] = st.slider("Creativity (Temperature)", 0.0, 1.0, st.session_state["temperature"], step=0.1)
    st.session_state["max_tokens"] = st.
