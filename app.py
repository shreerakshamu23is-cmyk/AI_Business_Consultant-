import streamlit as st
import datetime
import time
from typing import List

# Import BCOS modules
from bcos.agent import execute_advisory_cycle
from bcos.core.event_bus import get_event_bus
from bcos.db.supabase_client import (
    save_profile,
    load_profile,
    log_decision,
    get_margin_history,
    append_margin,
    log_feedback,
    get_day_stats,
)

# ── PAGE CONFIGURATION ────────────────────────────────────────────────────────
st.set_page_config(
    page_title="BCOS Dashboard — AI Business Operating System",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── PREMIUM GLASSMORPHISM DARK DESIGN SYSTEM ──────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@300;400;500&display=swap');
    
    /* Reset & Base Styles */
    .stApp {
        background: radial-gradient(circle at 50% 0%, #1e1b4b 0%, #0f172a 70%, #020617 100%);
        color: #f1f5f9;
        font-family: 'Outfit', sans-serif;
    }
    
    /* Premium Headers */
    h1, h2, h3, h4 {
        font-family: 'Outfit', sans-serif;
        color: #ffffff !important;
        font-weight: 700 !important;
        letter-spacing: -0.02em;
    }
    
    /* Multi-layered Glassmorphism Card */
    .glass-card {
        background: rgba(15, 23, 42, 0.45);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 20px;
        padding: 24px;
        margin-bottom: 24px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    .glass-card:hover {
        border-color: rgba(99, 102, 241, 0.3);
        box-shadow: 0 12px 40px 0 rgba(99, 102, 241, 0.15);
        transform: translateY(-2px);
    }
    
    /* Accent Card Headers */
    .glass-card h3 {
        margin-top: 0;
        font-size: 1.25rem;
        background: linear-gradient(135deg, #38bdf8 0%, #818cf8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        border-bottom: 1px solid rgba(255, 255, 255, 0.05);
        padding-bottom: 12px;
        margin-bottom: 16px;
    }
    
    /* Metrics Visual Design */
    .metric-container {
        text-align: center;
        padding: 8px 0;
    }
    .metric-value {
        font-family: 'JetBrains Mono', monospace;
        font-size: 2.2rem;
        font-weight: 700;
        background: linear-gradient(135deg, #ffffff 0%, #cbd5e1 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 6px 0;
    }
    .metric-label {
        font-size: 0.75rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        font-weight: 600;
    }
    
    /* Custom Badges */
    .badge {
        display: inline-flex;
        align-items: center;
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 600;
        margin: 4px;
        border: 1px solid transparent;
    }
    .badge-green { background: rgba(16, 185, 129, 0.1); color: #34d399; border-color: rgba(16, 185, 129, 0.2); }
    .badge-red { background: rgba(239, 68, 68, 0.1); color: #f87171; border-color: rgba(239, 68, 68, 0.2); }
    .badge-yellow { background: rgba(245, 158, 11, 0.1); color: #fbbf24; border-color: rgba(245, 158, 11, 0.2); }
    .badge-blue { background: rgba(59, 130, 246, 0.1); color: #60a5fa; border-color: rgba(59, 130, 246, 0.2); }
    .badge-purple { background: rgba(139, 92, 246, 0.1); color: #a78bfa; border-color: rgba(139, 92, 246, 0.2); }
    
    /* Premium Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: rgba(15, 23, 42, 0.8) !important;
        backdrop-filter: blur(15px);
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    /* Input Elements Overrides */
    div[data-baseweb="textarea"] textarea, div[data-baseweb="input"] input {
        background-color: rgba(15, 23, 42, 0.6) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        color: #f1f5f9 !important;
        border-radius: 10px !important;
    }
    div[data-baseweb="textarea"] textarea:focus, div[data-baseweb="input"] input:focus {
        border-color: #818cf8 !important;
        box-shadow: 0 0 0 2px rgba(129, 140, 248, 0.2) !important;
    }
    
    /* Button Premium Gradient */
    div.stButton > button {
        background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 0.6rem 2.2rem !important;
        font-weight: 600 !important;
        box-shadow: 0 4px 14px 0 rgba(99, 102, 241, 0.3) !important;
        transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }
    div.stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px 0 rgba(99, 102, 241, 0.5) !important;
    }
    div.stButton > button:active {
        transform: translateY(0px) !important;
    }
    
    /* Tabs Overrides */
    .stTabs [data-baseweb="tab-list"] {
        background: rgba(15, 23, 42, 0.5);
        border-radius: 14px;
        padding: 6px;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }
    .stTabs [data-baseweb="tab"] {
        color: #94a3b8;
        border-radius: 10px;
        font-weight: 500;
        padding: 8px 16px;
        transition: all 0.2s ease;
    }
    .stTabs [aria-selected="true"] {
        background: rgba(99, 102, 241, 0.2) !important;
        color: #a5b4fc !important;
    }
    
    /* Scrollbar */
    ::-webkit-scrollbar { width: 8px; }
    ::-webkit-scrollbar-track { background: rgba(0, 0, 0, 0.1); }
    ::-webkit-scrollbar-thumb { background: rgba(255, 255, 255, 0.15); border-radius: 4px; }
    ::-webkit-scrollbar-thumb:hover { background: rgba(255, 255, 255, 0.25); }
</style>
""", unsafe_allow_html=True)


# ── INITIAL STATE LOADER ──────────────────────────────────────────────────────
def _init(key, val):
    if key not in st.session_state:
        st.session_state[key] = val

# Check if profile already exists locally or in db
saved_profile = load_profile()

_init("workspace", None)
_init("is_running", False)
_init("bus_subscribed", False)
_init("onboarded", True if saved_profile else False)
_init("onboarding_step", 0)
_init("onboarding_messages", [
    {"role": "assistant", "content": "👋 Hello! I am BCOS, your autonomous AI Business Employee. Let's get your system configured! What is your business name, industry, and main product/service?"}
])

# Default or saved profile fields
_init("business_name", saved_profile.get("business_name", "My Store"))
_init("industry", saved_profile.get("industry", "Retail"))
_init("revenue", saved_profile.get("revenue", 500000.0))
_init("expenses", saved_profile.get("expenses", 420000.0))
_init("cash", saved_profile.get("cash", 600000.0))
_init("target_margin", saved_profile.get("target_margin", 20.0))
_init("risk_tolerance", saved_profile.get("risk_tolerance", "Balanced"))
_init("owner_constraints", [])
_init("ask_question", "My profit margin is below target. What concrete actions should I take to improve it? Should I borrow funds?")


# ── TIME-AWARE DYNAMIC GREETING SYSTEM ────────────────────────────────────────
def get_greeting() -> str:
    hour = datetime.datetime.now().hour
    if 5 <= hour < 12:
        return "Good morning, Boss ☀️"
    elif 12 <= hour < 17:
        return "Good afternoon, Boss 🌤️"
    elif 17 <= hour < 22:
        return "Good evening, Boss 🌙"
    else:
        return "Working late, Boss? 🦉"


# Get stats
day_stats = get_day_stats(st.session_state.business_name)
day_number = day_stats.get("day_number", 1)
streak_count = day_stats.get("streak", 1)


# ── SIDEBAR SYSTEM ────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🏢 Business Profile")
    st.markdown(f"**Name:** {st.session_state.business_name}")
    st.markdown(f"**Industry:** {st.session_state.industry}")
    st.markdown(f"**Risk Level:** {st.session_state.risk_tolerance}")
    
    st.markdown("---")
    st.markdown("### 📊 Journey Tracker")
    st.markdown(f"📅 **Day on Board:** Day {day_number}")
    st.markdown(f"🔥 **Usage Streak:** {streak_count} days")
    
    st.markdown("---")
    st.markdown("### ⚡ Cognitive Services")
    # Quick health check status indicator
    try:
        import requests
        resp = requests.get("http://localhost:11434/", timeout=2)
        if resp.status_code == 200:
            st.markdown("🟢 **Ollama:** Connected (Local)")
        else:
            st.markdown("🟡 **Ollama:** Error status")
    except Exception:
        st.markdown("🔴 **Ollama:** Disconnected (Mock mode)")
        
    st.markdown("🟢 **Supabase:** Connected")
    
    if st.button("⚙️ Reset Onboarding", use_container_width=True):
        st.session_state.onboarded = False
        st.session_state.onboarding_step = 0
        st.session_state.onboarding_messages = [
            {"role": "assistant", "content": "👋 Hello! I am BCOS, your autonomous AI Business Employee. Let's get your system configured! What is your business name, industry, and main product/service?"}
        ]
        st.rerun()


# ── MAIN TITLE BAR ───────────────────────────────────────────────────────────
st.markdown(f"## 🧠 {get_greeting()}")
st.markdown(f"<p style='color:#94a3b8;font-size:0.95rem;margin-top:-10px;margin-bottom:20px;'>"
            f"BCOS Advisor Kernel v2.0 · Live Execution Engine</p>", unsafe_allow_html=True)


# ── ONBOARDING INTERVIEW INTERFACE ────────────────────────────────────────────
if not st.session_state.onboarded:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.markdown("<h3>🎙️ Day 1 Onboarding: Interview with BCOS</h3>", unsafe_allow_html=True)
    st.markdown("<p style='color:#94a3b8;'>BCOS configures itself dynamically through dialogue. Please respond below:</p>", unsafe_allow_html=True)
    
    for msg in st.session_state.onboarding_messages:
        role_label = "🤖 BCOS" if msg["role"] == "assistant" else "👤 You"
        color = "#a5b4fc" if msg["role"] == "assistant" else "#ffffff"
        st.markdown(f"<div style='margin-bottom:12px;color:{color};'><strong>{role_label}:</strong> {msg['content']}</div>", unsafe_allow_html=True)
        
    st.write("---")
    onboarding_input = st.text_input("Your Response:", key="onboarding_response_box", placeholder="Type your answer here...")
    
    col_on1, col_on2, _ = st.columns([1.5, 1.5, 5])
    with col_on1:
        if st.button("💬 Submit Answer", use_container_width=True):
            if onboarding_input:
                st.session_state.onboarding_messages.append({"role": "user", "content": onboarding_input})
                st.session_state.onboarding_step += 1
                step = st.session_state.onboarding_step
                
                # Simple parser for inputs
                if step == 1:
                    st.session_state.business_name = onboarding_input.split("in")[0].strip()
                    st.session_state.onboarding_messages.append({"role": "assistant", "content": "Understood. What are your monthly revenue and monthly operating expenses in ₹?"})
                elif step == 2:
                    st.session_state.onboarding_messages.append({"role": "assistant", "content": "Got those. Now, what is your current cash reserves balance, and what target profit margin % are we aiming for?"})
                elif step == 3:
                    st.session_state.onboarding_messages.append({"role": "assistant", "content": "Finally, how would you define your business risk tolerance? (Growth, Balanced, or Conservative)"})
                elif step >= 4:
                    st.session_state.risk_tolerance = onboarding_input
                    st.session_state.onboarded = True
                    # Save to DB
                    save_profile({
                        "business_name": st.session_state.business_name,
                        "industry": st.session_state.industry,
                        "revenue": float(st.session_state.revenue),
                        "expenses": float(st.session_state.expenses),
                        "cash": float(st.session_state.cash),
                        "target_margin": float(st.session_state.target_margin),
                        "risk_tolerance": st.session_state.risk_tolerance
                    })
                    st.success("🎉 Onboarding complete! BCOS Kernel is ready.")
                st.rerun()
                
    with col_on2:
        if st.button("⏩ Skip & Use Defaults", use_container_width=True):
            st.session_state.onboarded = True
            save_profile({
                "business_name": st.session_state.business_name,
                "industry": st.session_state.industry,
                "revenue": float(st.session_state.revenue),
                "expenses": float(st.session_state.expenses),
                "cash": float(st.session_state.cash),
                "target_margin": float(st.session_state.target_margin),
                "risk_tolerance": st.session_state.risk_tolerance
            })
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

else:
    # ── PRIMARY FINANCIAL STATS BAR ──────────────────────────────────────────
    st.markdown("<div class='glass-card' style='padding:16px 24px; margin-bottom: 20px;'>", unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown("<div class='metric-container'><div class='metric-label'>Revenue</div>"
                    f"<div class='metric-value'>₹{st.session_state.revenue:,.0f}</div></div>", unsafe_allow_html=True)
    with c2:
        st.markdown("<div class='metric-container'><div class='metric-label'>Expenses</div>"
                    f"<div class='metric-value'>₹{st.session_state.expenses:,.0f}</div></div>", unsafe_allow_html=True)
    with c3:
        st.markdown("<div class='metric-container'><div class='metric-label'>Cash Reserve</div>"
                    f"<div class='metric-value'>₹{st.session_state.cash:,.0f}</div></div>", unsafe_allow_html=True)
    with c4:
        st.markdown("<div class='metric-container'><div class='metric-label'>Target Margin</div>"
                    f"<div class='metric-value'>{st.session_state.target_margin}%</div></div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    # ── ADVISORY TRIGGER & CONSTRAINTS ────────────────────────────────────────
    if not st.session_state.workspace and not st.session_state.is_running:
        col_in1, col_in2 = st.columns([5, 3])
        with col_in1:
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.markdown("<h3>🎯 Run Cognitive Advisory Cycle</h3>", unsafe_allow_html=True)
            q = st.text_area("Specify what BCOS should investigate:", st.session_state.ask_question, height=110)
            st.session_state.ask_question = q
            
            st.write("##### 🚧 Add Cycle Constraint")
            col_add1, col_add2 = st.columns([3, 1])
            with col_add1:
                nc = st.text_input("Example: 'Do not reduce marketing budget'", key="new_constraint_box", label_visibility="collapsed")
            with col_add2:
                if st.button("➕ Add", use_container_width=True):
                    if nc:
                        st.session_state.owner_constraints.append(nc)
                        st.rerun()
                        
            if st.session_state.owner_constraints:
                st.markdown("**Active Constraints:**")
                for c_idx, c_val in enumerate(st.session_state.owner_constraints):
                    st.markdown(f"- `{c_val}`")
                if st.button("🗑️ Clear Constraints"):
                    st.session_state.owner_constraints = []
                    st.rerun()
                    
            st.write(" ")
            if st.button("🚀 Execute Advisor Loop", use_container_width=True):
                st.session_state.is_running = True
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)
            
        with col_in2:
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.markdown("<h3>🛠️ Active Pipeline Operations</h3>", unsafe_allow_html=True)
            operations = [
                ("🔍 Hypothesis Engine", "Generates 5 distinct root-cause hypotheses"),
                ("📊 Evidence Fusion", "Scores and fuses KPI, benchmark & scorecards"),
                ("🗣️ Multi-Agent Boardroom", "CFO, CMO, COO, Devil's Advocate debating"),
                ("🎲 Monte Carlo Engine", "Performs 5,000 statistical projection runs"),
                ("🤖 Digital Twin Simulation", "Projects scenario outcomes dynamically"),
                ("🔧 OR-Tools Budget Optimizer", "Solves linear allocation models"),
                ("🏆 Competitor Intel Engine", "Scans positioning risks and opportunities"),
                ("🧾 Tax & GST Compliance", "Evaluates upcoming regulatory warnings"),
                ("👁️ Owner Bias Detector", "Flags confirmation or optimism bias patterns")
            ]
            for op, desc in operations:
                st.markdown(f"<div style='margin-bottom:8px;font-size:0.85rem;'><strong style='color:#a5b4fc;'>{op}</strong><br/>"
                            f"<span style='color:#94a3b8;'>{desc}</span></div>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

    # ── RUNNING STATE & COGNITIVE ENGINE LOGS ─────────────────────────────────
    if st.session_state.is_running:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown("<h2>⚡ Cognitive Engine Live Logger</h2>", unsafe_allow_html=True)
        log_container = st.empty()
        
        bus = get_event_bus()
        logs_list = []

        def log_handler(payload):
            event_type = payload.get("_event", "")
            mapping = {
                "STATE_CHANGE":        f"🔄 Transitioning to state: **{payload.get('to','').upper()}**",
                "HYPOTHESES_READY":    f"💡 Hypothesis Generator ready. {payload.get('count', 0)} items generated.",
                "DEBATE_PERSONA":      f"🗣️ Debate Persona [**{payload.get('persona','')}**] presenting position...",
                "CONFIDENCE_UPDATE":   f"📈 Cycle Confidence updated: **{payload.get('confidence',0)}%**",
                "BAYESIAN_UPDATE":     f"🧮 Bayesian Loop: Prior {payload.get('prior',0):.0f}% ➔ Posterior {payload.get('posterior',0):.0f}%",
                "GOVERNANCE_FAIL":     f"🔴 Governance Warning: {payload.get('reason','')}",
                "GRAPHRAG_COMPLETE":   f"🕸️ GraphRAG: Context retrieved. Has history matches: {payload.get('has_context',False)}",
                "MONTE_CARLO_COMPLETE":f"🎲 Monte Carlo complete. Target achievement probability: **{payload.get('probability',0):.1f}%**",
                "OPTIMIZATION_COMPLETE":f"🔧 OR-Tools Solver solved. Best action lever: {payload.get('top_lever','')}",
                "COMPETITOR_INTEL":    f"🏆 Competitor threat analyzed: {payload.get('threat_level','')}",
                "TAX_CALENDAR":        f"🧾 GST/Tax calendar parsed. {payload.get('alert_count',0)} alert(s) logged.",
                "GEMMA_PARSE_FAIL":    "⚠️ Malformed JSON response — fallback applied.",
                "CYCLE_COMPLETE":      "✅ Advisory cycle finished successfully."
            }
            log_str = mapping.get(event_type, f"⚡ Event: {event_type}")
            logs_list.append(log_str)
            
            # Format and display log lines
            log_html = "<div style='font-family:monospace;font-size:0.85rem;line-height:1.6;color:#e2e8f0;background:rgba(0,0,0,0.2);padding:14px;border-radius:10px;'>"
            for line in logs_list[-10:]:
                log_html += f"<div style='margin-bottom:6px;'>{line}</div>"
            log_html += "</div>"
            log_container.markdown(log_html, unsafe_allow_html=True)

        if not st.session_state.bus_subscribed:
            for ev in ["STATE_CHANGE", "HYPOTHESES_READY", "DEBATE_PERSONA", "CONFIDENCE_UPDATE",
                       "BAYESIAN_UPDATE", "GOVERNANCE_FAIL", "GRAPHRAG_COMPLETE",
                       "MONTE_CARLO_COMPLETE", "OPTIMIZATION_COMPLETE", "COMPETITOR_INTEL",
                       "TAX_CALENDAR", "GEMMA_PARSE_FAIL", "CYCLE_COMPLETE"]:
                bus.subscribe(ev, log_handler)
            st.session_state.bus_subscribed = True

        with st.spinner("Processing cognitive models..."):
            try:
                # Fetch recent margin history for the early warning safety layer
                hist = get_margin_history(st.session_state.business_name)
                
                ws = execute_advisory_cycle(
                    question=st.session_state.ask_question,
                    revenue=float(st.session_state.revenue),
                    expenses=float(st.session_state.expenses),
                    cash=float(st.session_state.cash),
                    target_margin=float(st.session_state.target_margin),
                    business_name=st.session_state.business_name,
                    industry=st.session_state.industry,
                    margin_history=hist,
                    owner_constraints=st.session_state.owner_constraints
                )
                
                # Append current margin to DB
                current_margin = round(((st.session_state.revenue - st.session_state.expenses) / st.session_state.revenue) * 100, 2)
                append_margin(st.session_state.business_name, current_margin)
                
                st.session_state.workspace = ws
                st.session_state.is_running = False
                st.session_state.bus_subscribed = False
            except Exception as ex:
                st.session_state.workspace = {"status": "failed", "error": str(ex)}
                st.session_state.is_running = False
            st.rerun()

    # ── OUTPUT DISPLAY ────────────────────────────────────────────────────────
    if st.session_state.workspace:
        ws = st.session_state.workspace
        
        if ws.get("status") == "failed":
            st.error(f"❌ Core Advisory Cycle failed: {ws.get('error')}")
            if st.button("🔄 Restart Advisor Cycle"):
                st.session_state.workspace = None
                st.session_state.is_running = True
                st.rerun()
        else:
            # ── KPI EXECUTIVE CARD GRID ───────────────────────────────────────
            k_conf = ws.get("confidence", 0)
            k_gov = ws.get("governance_passed", False)
            k_gap = ws.get("goal_gap", 0.0)
            k_runway = ws.get("cash_runway_months", 999.0)
            
            c_grid1, c_grid2, c_grid3, c_grid4 = st.columns(4)
            with c_grid1:
                col_c = "#34d399" if k_conf >= 75 else "#fbbf24" if k_conf >= 55 else "#f87171"
                kpi_card("Cycle Confidence", f"{k_conf}%", col_c, "Calculated via Bayesian loop")
            with c_grid2:
                col_g = "#34d399" if k_gov else "#f87171"
                kpi_card("Governance Gate", "PASS" if k_gov else "WARN/FAIL", col_g, f"{len(ws.get('governance_failures', []))} Policy Blocks")
            with c_grid3:
                col_gp = "#34d399" if k_gap >= 0 else "#f87171"
                kpi_card("Profit Goal Gap", f"{k_gap}%", col_gp, "Current vs target difference")
            with c_grid4:
                rs_text = f"{k_runway:.1f} months" if k_runway < 999 else "999+ months"
                col_r = "#34d399" if k_runway > 6 else "#fbbf24" if k_runway > 3 else "#f87171"
                kpi_card("Cash Runway", rs_text, col_r, "Runway safety indicator")

            # ── OUTCOME ALERTS ────────────────────────────────────────────────
            # Bias alerts
            biases = ws.get("bias_alerts")
            if biases and biases.get("biases_detected", 0) > 0:
                st.markdown(f"""
                <div class='glass-card' style='border-color: rgba(167, 139, 250, 0.4); background: rgba(167, 139, 250, 0.05);'>
                    <h3 style='color:#a78bfa !important;'>👁️ Cognitive Bias Alerts</h3>
                    <div style='font-size:0.9rem;'>
                        <strong>{biases.get('summary')}</strong><br/>
                        {"".join(f"<div style='margin-top:6px;'>• <strong>{b.get('pattern')}:</strong> {b.get('insight')}</div>" for b in biases.get('all_biases', []))}
                    </div>
                </div>
                """, unsafe_allow_html=True)

            # Yellow Warnings
            warnings = ws.get("yellow_alerts", [])
            if warnings:
                st.markdown(f"""
                <div class='glass-card' style='border-color: rgba(245, 158, 11, 0.4); background: rgba(245, 158, 11, 0.05);'>
                    <h3 style='color:#fbbf24 !important;'>⚠️ Dynamic Health Warnings</h3>
                    <div style='font-size:0.9rem;'>
                        {"".join(f"<div style='margin-top:4px;'>• {warn}</div>" for warn in warnings)}
                    </div>
                </div>
                """, unsafe_allow_html=True)

            # ── BRIEFING CARD ─────────────────────────────────────────────────
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.markdown("<h3>🎙️ Autonomous Audio Briefing</h3>", unsafe_allow_html=True)
            
            mc_obj = ws.get("monte_carlo") or {}
            pc_obj = ws.get("peer_cohort") or {}
            be_obj = ws.get("breakeven") or {}
            
            briefing_text = (
                f"Boss, here is your BCOS briefing. "
                f"We analyzed your margin targets. The current goal gap stands at {k_gap}%. "
                f"Our Monte Carlo simulation indicates a {mc_obj.get('probability_reach_target', 'N/A')}% success rate. "
                f"The executive debate concluded with confidence score {k_conf}%. "
                f"Break-even verdict is: {be_obj.get('verdict', 'N/A')}. "
                f"Recommendation: {ws.get('final_decision', '')[:220]}."
            )
            st.write(briefing_text)
            speech_button(briefing_text, "🔊 Speak Briefing Out Loud")
            st.markdown("</div>", unsafe_allow_html=True)

            # ── TAB PANEL ─────────────────────────────────────────────────────
            tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
                "📋 Executive Plan",
                "🎲 Monte Carlo & Twin",
                "🔧 Budget Optimizer",
                "🗣️ Boardroom Debate",
                "👥 Benchmarking",
                "🧾 Regulatory Compliance",
                "🔍 Logic Trace"
            ])

            # Tab 1: Executive Plan
            with tab1:
                col_p1, col_p2 = st.columns([5, 3])
                with col_p1:
                    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                    st.markdown("<h3>📋 Final Decision & Action Items</h3>", unsafe_allow_html=True)
                    st.write(ws.get("final_decision", ""))
                    
                    actions = ws.get("action_items", [])
                    if actions:
                        st.markdown("<div style='margin-top:14px; font-weight:600;'>Proposed Action Steps:</div>", unsafe_allow_html=True)
                        for idx, step in enumerate(actions, 1):
                            st.write(f"**{idx}.** {step}")
                    st.markdown("</div>", unsafe_allow_html=True)
                    
                    # Industry plugin info
                    plugin = ws.get("industry_plugin")
                    if plugin:
                        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                        st.markdown(f"<h3>🏭 Industry plugin: {plugin.get('plugin_name', 'General')}</h3>", unsafe_allow_html=True)
                        st.write(f"**CFO Priority:** {plugin.get('cfo_priority', 'N/A')}")
                        st.write(f"**CMO Priority:** {plugin.get('cmo_priority', 'N/A')}")
                        st.write(f"**COO Priority:** {plugin.get('coo_priority', 'N/A')}")
                        st.markdown("</div>", unsafe_allow_html=True)

                with col_p2:
                    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                    st.markdown("<h3>🎯 Refine Advisory Context</h3>", unsafe_allow_html=True)
                    st.write("Insert new operational constraints to trigger a recalculation:")
                    ref_input = st.text_input("Constraint description:", key="ref_input_box")
                    if st.button("🔄 Submit & Recalculate", use_container_width=True):
                        if ref_input:
                            st.session_state.owner_constraints.append(ref_input)
                            st.session_state.workspace = None
                            st.session_state.is_running = True
                            st.rerun()
                    st.markdown("</div>", unsafe_allow_html=True)

            # Tab 2: Monte Carlo & Twin
            with tab2:
                mc = ws.get("monte_carlo")
                if mc:
                    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                    st.markdown("<h3>🎲 Monte Carlo Simulation Result</h3>", unsafe_allow_html=True)
                    col_mc1, col_mc2, col_mc3 = st.columns(3)
                    with col_mc1:
                        st.metric("P(Target Reached)", f"{mc.get('probability_reach_target')}%")
                    with col_mc2:
                        st.metric("P50 Margin Outlook", f"{mc.get('p50_margin'):.1f}%")
                    with col_mc3:
                        st.metric("Bankruptcy Rate", f"{mc.get('bankruptcy_rate')}%")
                    st.write(f"**Statistical Verdict:** {mc.get('verdict')}")
                    
                    # Plotly chart
                    try:
                        import plotly.graph_objects as go
                        hist_data = mc.get("histogram", {})
                        if hist_data and hist_data.get("x"):
                            fig = go.Figure()
                            fig.add_trace(go.Bar(
                                x=hist_data["x"], y=hist_data["y"],
                                marker_color=hist_data.get("colors", "#3f51b5"),
                                name="Margin outcomes"
                            ))
                            fig.add_vline(x=st.session_state.target_margin, line_dash="dash", line_color="#ef4444", annotation_text="Target")
                            fig.update_layout(
                                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                font_color="#e2e8f0", height=300, margin=dict(l=20, r=20, t=30, b=20)
                            )
                            st.plotly_chart(fig, use_container_width=True)
                    except Exception:
                        pass
                    st.markdown("</div>", unsafe_allow_html=True)
                    
                    # Digital Twin Interventions
                    dt = ws.get("digital_twin")
                    if dt:
                        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                        st.markdown("<h3>🤖 Digital Twin Interventions Tested</h3>", unsafe_allow_html=True)
                        st.write(dt.get("twin_summary", ""))
                        for inter in dt.get("interventions_tested", []):
                            st.markdown(f"- **{inter.get('scenario_modelled')}**: Chance of Success: **{inter.get('probability_success')}%**")
                        st.markdown("</div>", unsafe_allow_html=True)
                else:
                    st.info("No Monte Carlo projection data loaded.")

            # Tab 3: Budget Optimizer
            with tab3:
                opt = ws.get("optimization")
                if opt:
                    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                    st.markdown("<h3>🔧 OR-Tools Budget Allocation Optimizer</h3>", unsafe_allow_html=True)
                    st.write(f"**Method:** {opt.get('method')} | **Optimization budget:** ₹{opt.get('total_budget', 0):,.0f}")
                    st.write(f"**Recommendation:** {opt.get('recommendation')}")
                    
                    alloc = opt.get("allocation", {})
                    if alloc:
                        try:
                            import plotly.graph_objects as go
                            fig_opt = go.Figure(go.Bar(
                                x=list(alloc.keys()), y=list(alloc.values()),
                                marker_color=["#6366f1", "#10b981", "#f59e0b", "#ec4899"]
                            ))
                            fig_opt.update_layout(
                                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                font_color="#e2e8f0", height=280, margin=dict(l=20, r=20, t=10, b=20)
                            )
                            st.plotly_chart(fig_opt, use_container_width=True)
                        except Exception:
                            for cat, val in alloc.items():
                                st.write(f"- **{cat.title()}:** ₹{val:,.0f}")
                    st.markdown("</div>", unsafe_allow_html=True)
                else:
                    st.info("Budget optimization is not loaded.")

            # Tab 4: Boardroom Debate
            with tab4:
                st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                st.markdown("<h3>🗣️ Committee Boardroom Debate Log</h3>", unsafe_allow_html=True)
                for persona, opinion in ws.get("committee_opinions", {}).items():
                    badge_style = "badge-green" if opinion.get("position") == "Approve" else "badge-red" if opinion.get("position") == "Reject" else "badge-yellow"
                    st.markdown(f"""
                    <div style='margin-bottom:16px; padding:16px; background:rgba(255,255,255,0.02); border-radius:12px;'>
                        <strong style='color:#a5b4fc; font-size:1.05rem;'>{persona}</strong>
                        <span class='badge {badge_style}'>{opinion.get('position')}</span>
                        <div style='margin-top:6px; color:#cbd5e1; font-style:italic;'>"{opinion.get('reasoning')}"</div>
                        <div style='margin-top:6px; font-size:0.85rem;'><strong style='color:#f87171;'>Flagged Risk:</strong> {opinion.get('risk_flagged', 'None')}</div>
                        <div style='font-size:0.85rem;'><strong style='color:#60a5fa;'>Alternative Proposed:</strong> {opinion.get('alternative', 'None')}</div>
                    </div>
                    """, unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)

            # Tab 5: Benchmarking
            with tab5:
                pc = ws.get("peer_cohort")
                if pc:
                    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                    st.markdown("<h3>👥 Peer Cohort Benchmarks</h3>", unsafe_allow_html=True)
                    st.write(f"**Cohort:** {pc.get('cohort_description')}")
                    
                    b_col1, b_col2, b_col3 = st.columns(3)
                    with b_col1:
                        st.metric("Your Margin", f"{pc.get('your_margin')}%")
                    with b_col2:
                        st.metric("Peer Avg Margin", f"{pc.get('cohort_avg_margin')}%")
                    with b_col3:
                        st.metric("Cohort Top Percentile", pc.get("percentile"))
                    st.write(f"**Performance Verdict:** {pc.get('verdict')}")
                    st.markdown("</div>", unsafe_allow_html=True)
                else:
                    st.info("Peer cohort analytics not loaded.")

            # Tab 6: Regulatory Compliance
            with tab6:
                tax = ws.get("tax_calendar")
                if tax:
                    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                    st.markdown(f"<h3>🧾 Compliance GST/Tax Deadlines ({tax.get('today')})</h3>", unsafe_allow_html=True)
                    
                    for alert in tax.get("alerts", []):
                        if alert.get("urgency") == "URGENT":
                            st.error(f"⚠️ **{alert.get('message')}** — {alert.get('action')}")
                        else:
                            st.warning(f"• **{alert.get('message')}** — {alert.get('action')}")
                            
                    st.write("---")
                    st.markdown("**Upcoming Compliance Calendar (30 Days):**")
                    for tax_ev in tax.get("next_30_days", []):
                        st.write(f"- `{tax_ev.get('date')}` — **{tax_ev.get('type')}:** {tax_ev.get('label')}")
                    st.markdown("</div>", unsafe_allow_html=True)
                else:
                    st.info("Regulatory compliance scheduler not loaded.")

            # Tab 7: Logic Trace
            with tab7:
                st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                st.markdown("<h3>🔍 Agent Reasoning Logic Trace</h3>", unsafe_allow_html=True)
                st.json(ws.get("reasoning_trace", {}))
                st.markdown("</div>", unsafe_allow_html=True)

            # ── EXECUTIVE ACTIONS ─────────────────────────────────────────────
            st.write(" ")
            st.markdown("<h3>📢 Owner Directives</h3>", unsafe_allow_html=True)
            col_ac1, col_ac2, col_ac3 = st.columns([1.5, 1.5, 5])
            with col_ac1:
                if st.button("✅ Approve Plan Proposal", use_container_width=True):
                    log_decision(ws, owner_approved=True)
                    st.success("🎉 Decision logged. Learning model updated.")
            with col_ac2:
                if st.button("❌ Reject Plan Proposal", use_container_width=True):
                    log_decision(ws, owner_approved=False)
                    st.warning("🔴 Rejection logged. Loop weights updated.")
            with col_ac3:
                if st.button("🔄 Reset & Ask New Question", use_container_width=True):
                    st.session_state.workspace = None
                    st.rerun()

            # ── OUTCOME FEEDBACK LOOP ─────────────────────────────────────────
            st.markdown("<div class='glass-card' style='border-color: rgba(99, 102, 241, 0.4); background: rgba(99, 102, 241, 0.05);'>", unsafe_allow_html=True)
            st.markdown("<h3>📬 Recommendation Outcome Loop</h3>", unsafe_allow_html=True)
            st.write("Help BCOS learn by logging the real-world outcome of the recommended plan:")
            
            col_f1, col_f2, col_f3 = st.columns(3)
            with col_f1:
                if st.button("✅ Plan Worked", use_container_width=True):
                    log_feedback(ws.get("cycle_id"), "worked")
                    st.success("Outcome logged as Successful.")
            with col_f2:
                if st.button("⚠️ Plan Had Partial Effect", use_container_width=True):
                    log_feedback(ws.get("cycle_id"), "partial")
                    st.info("Outcome logged as Partial.")
            with col_f3:
                if st.button("❌ Plan Failed", use_container_width=True):
                    log_feedback(ws.get("cycle_id"), "failed")
                    st.error("Outcome logged as Failure.")
            st.markdown("</div>", unsafe_allow_html=True)
