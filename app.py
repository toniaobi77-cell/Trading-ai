import streamlit as st, base64, sqlite3, pandas as pd, io, datetime, json
from PIL import Image

st.set_page_config(page_title="Axel F AI Trader", page_icon="⚡", layout="wide")

if "authenticated" not in st.session_state: st.session_state["authenticated"] = False
if "current_page" not in st.session_state: st.session_state["current_page"] = "Home"
if "selected_model_persona" not in st.session_state: st.session_state["selected_model_persona"] = "Master Analyst"
if "chat_history" not in st.session_state: st.session_state["chat_history"] = []
if "custom_bg_b64" not in st.session_state: st.session_state["custom_bg_b64"] = None
if "bg_opacity" not in st.session_state: st.session_state["bg_opacity"] = 0.25

custom_bg_css = ""
if st.session_state["custom_bg_b64"]:
    op = st.session_state["bg_opacity"]
    custom_bg_css = f""".stApp {{ background: linear-gradient(rgba(10,10,10,{1-op}), rgba(10,10,10,{1-op})), url("data:image/png;base64,{st.session_state['custom_bg_b64']}") !important; background-size: cover !important; background-position: center !important; background-attachment: fixed !important; }}"""

st.markdown(f"""<style>.stApp {{ background-color: #0A0A0A; color: #FFFFFF; font-family: sans-serif; }} {custom_bg_css} .terminal-card {{ background: rgba(26,26,26,0.85); border: 1px solid rgba(0,229,255,0.3); border-radius: 12px; padding: 20px; margin-bottom: 15px; backdrop-filter: blur(10px); }} section[data-testid="stSidebar"] {{ background-color: #121212; border-right: 1px solid rgba(0,229,255,0.2); }} .stButton>button {{ width: 100%; border-radius: 8px; height: 3em; background: linear-gradient(135deg, #0099FF 0%, #00E5FF 100%); color: #0A0A0A; font-weight: bold; border: none; }} div[data-testid="stMetricValue"] {{ color: #00E5FF !important; }}</style>""", unsafe_allow_html=True)

GROUP_PASSWORD = "TRADING_GROUP_2026"
if not st.session_state["authenticated"]:
    st.markdown("<br><br>", unsafe_allow_html=True)
    _, col2, _ = st.columns([1, 1.5, 1])
    with col2:
        st.markdown("<div class='terminal-card' style='text-align:center;'><h1 style='color:#00E5FF;'>⚡ Axel F AI Trader</h1><p>Enter password to unlock terminal</p></div>", unsafe_allow_html=True)
        pwd = st.text_input("Access Key", type="password")
        if st.button("Unlock Terminal"):
            if pwd == GROUP_PASSWORD:
                st.session_state["authenticated"] = True
                st.rerun()
            else: st.error("Invalid password key.")
    st.stop()

def init_db():
    conn = sqlite3.connect("trade_journal.db")
    conn.cursor().execute("CREATE TABLE IF NOT EXISTS journal (id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT, symbol TEXT, action TEXT, entry_price REAL, exit_price REAL, stop_loss REAL, take_profit REAL, pnl REAL, rrr REAL, notes TEXT, strategy TEXT)")
    conn.commit(); conn.close()
init_db()

def fetch_journal():
    conn = sqlite3.connect("trade_journal.db")
    df = pd.read_sql_query("SELECT * FROM journal ORDER BY id DESC", conn)
    conn.close()
    return df

def analyze_with_gemini(image_bytes, api_key, model_name, system_prompt):
    import google.generativeai as genai
    genai.configure(api_key=api_key.strip())
    img = Image.open(io.BytesIO(image_bytes))
    clean_m = model_name.replace("-latest", "").replace("models/", "")
    for m in [clean_m, "gemini-1.5-flash", "gemini-1.5-pro", "gemini-2.0-flash"]:
        try: return genai.GenerativeModel(m).generate_content([system_prompt, img]).text
        except Exception: pass
    try:
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                try: return genai.GenerativeModel(m.name).generate_content([system_prompt, img]).text
                except Exception: pass
    except Exception: pass
    raise Exception("Gemini vision analysis error. Please check your API key.")

def analyze_with_openai(image_bytes, api_key, model_name, system_prompt):
    from openai import OpenAI
    b64 = base64.b64encode(image_bytes).decode('utf-8')
    return OpenAI(api_key=api_key.strip()).chat.completions.create(model=model_name, messages=[{"role": "user", "content": [{"type": "text", "text": system_prompt}, {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}}]}], max_tokens=1000).choices[0].message.content

def analyze_with_anthropic(image_bytes, api_key, model_name, system_prompt):
    import anthropic
    b64 = base64.b64encode(image_bytes).decode('utf-8')
    return anthropic.Anthropic(api_key=api_key.strip()).messages.create(model=model_name, max_tokens=1000, messages=[{"role": "user", "content": [{"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": b64}}, {"type": "text", "text": system_prompt}]}]).content[0].text

with st.sidebar:
    st.markdown("## ⚡ Axel F AI Trader")
    st.caption("VIP Terminal v3.0")
    st.divider()
    for p in ["Home", "AI Chat", "AI Models", "Chart Analysis", "Trade Journal", "Settings", "About"]:
        if st.button(f"📌 {p}", key=f"nav_{p}"): st.session_state["current_page"] = p; st.rerun()
    st.divider()
    provider = st.selectbox("AI Provider", ["Google Gemini", "OpenAI", "Anthropic"])
    if provider == "Google Gemini":
        model_name = st.selectbox("Model", ["gemini-1.5-flash", "gemini-1.5-pro", "gemini-2.0-flash"])
        api_key = st.text_input("Gemini Key", type="password")
    elif provider == "OpenAI":
        model_name = st.selectbox("Model", ["gpt-5.6-luna", "gpt-5.6-terra", "gpt-5.6-sol"])
        api_key = st.text_input("OpenAI Key", type="password")
    else:
        model_name = st.selectbox("Model", ["claude-3-5-sonnet-20241022", "claude-3-haiku-20240307"])
        api_key = st.text_input("Anthropic Key", type="password")
    st.divider()
    if st.button("🔒 Lock Terminal"): st.session_state["authenticated"] = False; st.rerun()

cp = st.session_state["current_page"]

if cp == "Home":
    st.markdown(f"<div class='terminal-card'><h1 style='color:#00E5FF;'>⚡ Axel F AI Trader Terminal</h1><p>Intelligence. Precision. Strength. Confidence.</p><p style='color:#0099FF;'>Status: <span style='color:#00E5FF;'>● ONLINE</span> | Model: <b>{st.session_state['selected_model_persona']}</b></p></div>", unsafe_allow_html=True)
    with st.expander("🖼️ Upload Custom Background from Gallery"):
        f = st.file_uploader("Upload background image...", type=["png", "jpg", "jpeg", "webp"])
        if f: st.session_state["custom_bg_b64"] = base64.b64encode(f.getvalue()).decode(); st.success("Background applied!"); st.rerun()
        st.session_state["bg_opacity"] = st.slider("Background Opacity", 0.05, 0.80, st.session_state["bg_opacity"], step=0.05)
        if st.session_state["custom_bg_b64"] and st.button("🗑️ Reset Background"): st.session_state["custom_bg_b64"] = None; st.rerun()
    c1, c2, c3, c4 = st.columns(4)
    if c1.button("💬 AI Chat"): st.session_state["current_page"] = "AI Chat"; st.rerun()
    if c2.button("📈 Chart Analysis"): st.session_state["current_page"] = "Chart Analysis"; st.rerun()
    if c3.button("📓 Trade Journal"): st.session_state["current_page"] = "Trade Journal"; st.rerun()
    if c4.button("🧠 AI Models"): st.session_state["current_page"] = "AI Models"; st.rerun()

elif cp == "AI Models":
    st.title("🧠 Specialist AI Models")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("<div class='terminal-card'><h3 style='color:#00E5FF;'>👑 Master Analyst</h3><p>Technical + SMC + Math rules.</p></div>", unsafe_allow_html=True)
        if st.button("Activate Master Analyst"): st.session_state["selected_model_persona"] = "Master Analyst"; st.success("Master Analyst Active!")
        st.markdown("<div class='terminal-card'><h3 style='color:#00E5FF;'>🏛️ SMC Expert</h3><p>Order Blocks, FVG, CHoCH, and BOS.</p></div>", unsafe_allow_html=True)
        if st.button("Activate SMC Expert"): st.session_state["selected_model_persona"] = "Smart Money Concepts Expert"; st.success("SMC Expert Active!")
    with c2:
        st.markdown("<div class='terminal-card'><h3 style='color:#00E5FF;'>📈 Technical Analyst</h3><p>Trend, S/R, Breakouts, Patterns.</p></div>", unsafe_allow_html=True)
        if st.button("Activate Technical Analyst"): st.session_state["selected_model_persona"] = "Technical Analyst"; st.success("Technical Analyst Active!")
        st.markdown("<div class='terminal-card'><h3 style='color:#00E5FF;'>📐 Mathematical Analyst</h3><p>Fibonacci, ATR Volatility, Sizing.</p></div>", unsafe_allow_html=True)
        if st.button("Activate Math Analyst"): st.session_state["selected_model_persona"] = "Mathematical Analysis"; st.success("Math Analyst Active!")

elif cp == "AI Chat":
    st.title(f"💬 AI Chat — Active: {st.session_state['selected_model_persona']}")
    if st.button("🗑️ Clear Chat"): st.session_state["chat_history"] = []; st.rerun()
    for msg in st.session_state["chat_history"]:
        with st.chat_message(msg["role"]): st.markdown(msg["content"])
    prompt = st.chat_input("Ask Axel F AI Trader...")
    if prompt:
        st.session_state["chat_history"].append({"role": "user", "content": prompt})
        with st.chat_message("user"): st.markdown(prompt)
        with st.chat_message("assistant"):
            if not api_key: st.error("Enter API Key in sidebar.")
            else:
                with st.spinner("Axel F AI thinking..."):
                    try:
                        sys_p = f"Act as {st.session_state['selected_model_persona']} for Axel F AI Trader. Provide expert trading analysis."
                        full_p = f"{sys_p}\n\nQuery: {prompt}"
                        if provider == "Google Gemini":
                            import google.generativeai as genai
                            genai.configure(api_key=api_key.strip())
                            res = genai.GenerativeModel("gemini-1.5-flash").generate_content(full_p).text
                        elif provider == "OpenAI":
                            from openai import OpenAI
                            res = OpenAI(api_key=api_key.strip()).chat.completions.create(model=model_name, messages=[{"role": "user", "content": full_p}]).choices[0].message.content
                        else:
                            import anthropic
                            res = anthropic.Anthropic(api_key=api_key.strip()).messages.create(model=model_name, max_tokens=1000, messages=[{"role": "user", "content": full_p}]).content[0].text
                        st.markdown(res); st.session_state["chat_history"].append({"role": "assistant", "content": res})
                    except Exception as e: st.error(f"Chat Error: {str(e)}")

elif cp == "Chart Analysis":
    st.title("📊 Vision Chart Analysis Terminal")
    c1, c2 = st.columns([1, 1.2])
    with c1:
        st.subheader("1. Upload Screenshot")
        up_f = st.file_uploader("Upload chart...", type=["png", "jpg", "jpeg", "webp"])
        strat = st.selectbox("Strategy", ["SMC/ICT", "Classic Price Action", "Indicator-Based", "Scalping"])
        tf = st.selectbox("Timeframe", ["Scalp (1m-5m)", "Day Trade (15m-1H)", "Swing (4H-Daily)"])
        rrr = st.slider("Target RRR", 1.0, 5.0, 2.0, step=0.5)
        img_b = up_f.getvalue() if up_f else None
        if img_b: st.image(Image.open(io.BytesIO(img_b)), use_container_width=True)
        btn = st.button("🔍 Generate AI Analysis Report")
    with c2:
        st.subheader("2. AI Analysis Report Card")
        if btn:
            if not api_key: st.error("Enter API Key in sidebar.")
            elif not img_b: st.error("Upload a chart first.")
            else:
                with st.spinner("Analyzing chart structure..."):
                    try:
                        sys_p = f"Act as Axel F AI Trader ({st.session_state['selected_model_persona']}). Analyze chart with strategy {strat}, horizon {tf}, target RRR 1:{rrr}. Output Entry, Stop Loss, Take Profit, Market Structure, and Confidence Score."
                        if provider == "Google Gemini": report = analyze_with_gemini(img_b, api_key, model_name, sys_p)
                        elif provider == "OpenAI": report = analyze_with_openai(img_b, api_key, model_name, sys_p)
                        else: report = analyze_with_anthropic(img_b, api_key, model_name, system_prompt=sys_p)
                        st.success("Analysis Complete!"); st.markdown(report)
                    except Exception as e: st.error(f"Analysis error: {str(e)}")

elif cp == "Trade Journal":
    st.title("📓 Trade Journal & Analytics")
    df = fetch_journal()
    if not df.empty:
        tot, wins = len(df), len(df[df['pnl'] > 0])
        m1, m2, m3 = st.columns(3)
        m1.metric("Total Trades", tot)
        m2.metric("Win Rate", f"{(wins/tot*100):.1f}%")
        m3.metric("Total PnL ($)", f"${df['pnl'].sum():,.2f}")
        st.divider(); st.dataframe(df, use_container_width=True)
    else: st.info("No logged trades yet.")

elif cp == "Settings":
    st.title("⚙️ Terminal Settings")
    st.subheader("🖼️ Custom Background Styling")
    bg_s = st.file_uploader("Upload background image...", type=["png", "jpg", "jpeg", "webp"], key="set_bg")
    if bg_s: st.session_state["custom_bg_b64"] = base64.b64encode(bg_s.getvalue()).decode(); st.success("Background saved!"); st.rerun()
    st.session_state["bg_opacity"] = st.slider("Background Opacity", 0.05, 0.80, st.session_state["bg_opacity"], step=0.05)
    if st.session_state["custom_bg_b64"] and st.button("🗑️ Clear Background"): st.session_state["custom_bg_b64"] = None; st.rerun()

elif cp == "About":
    st.title("ℹ️ About Axel F AI Trader")
    st.markdown("### ⚡ Axel F AI Trader — VIP Terminal v3.0\nPremium multi-model AI trading platform for quantitative analysis, SMC, and risk management.")
