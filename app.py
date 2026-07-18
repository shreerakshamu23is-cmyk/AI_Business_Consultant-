import streamlit as st
from typing import List
from bcos.agent import execute_advisory_cycle
from bcos.core.event_bus import get_event_bus
from bcos.core.memory.manager import get_memory_manager

# ── CONFIG & STYLING ──────────────────────────────────────────────────────────

st.set_page_config(page_title="BCOS - AI Business Employee", page_icon="🧠", layout="wide")

# Premium Dark Glassmorphism CSS
st.markdown("""
<style>
    /* Main Background */
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
        color: #e2e8f0;
        font-family: 'Inter', sans-serif;
    }
    /* Headers */
    h1, h2, h3 {
        color: #f8fafc !important;
        font-weight: 600 !important;
    }
    /* Glassmorphism Cards */
    .glass-card {
        background: rgba(30, 41, 59, 0.4);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 24px;
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.1);
    }
    .glass-card h3 {
        margin-top: 0;
        color: #38bdf8 !important;
    }
    /* Persona colors */
    .persona-cfo { color: #f87171; font-weight: bold; }
    .persona-cmo { color: #34d399; font-weight: bold; }
    .persona-coo { color: #fbbf24; font-weight: bold; }
    .persona-da  { color: #c084fc; font-weight: bold; }
    
    /* Metrics */
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #f8fafc;
    }
    .metric-label {
        font-size: 0.875rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    /* Button styling */
    div.stButton > button {
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 2rem;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    div.stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(59, 130, 246, 0.4);
        border: none;
    }
    /* Expander styling */
    .streamlit-expanderHeader {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)

# ── STATE MANAGEMENT ──────────────────────────────────────────────────────────

if 'workspace' not in st.session_state:
    st.session_state.workspace = None
if 'is_running' not in st.session_state:
    st.session_state.is_running = False
if 'bus_subscribed' not in st.session_state:
    st.session_state.bus_subscribed = False

# ── HELPER: RENDER GLASS CARD ─────────────────────────────────────────────────

def glass_card(title: str, content: str):
    st.markdown(f"""
    <div class="glass-card">
        <h3>{title}</h3>
        <div>{content}</div>
    </div>
    """, unsafe_allow_html=True)

# ── UI HEADER ─────────────────────────────────────────────────────────────────

st.markdown("<h1>🧠 BCOS — Business Cognitive Operating System</h1>", unsafe_allow_html=True)
st.markdown("<p style='color: #94a3b8; font-size: 1.1rem; margin-bottom: 2rem;'>Your autonomous AI business employee. Not a chatbot. Not a dashboard.</p>", unsafe_allow_html=True)

# ── SCREEN 1: INPUT ───────────────────────────────────────────────────────────

col1, col2 = st.columns([1, 1])

with col1:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.markdown("<h3>🏢 Business Context</h3>", unsafe_allow_html=True)
    business_name = st.text_input("Business Name", "My Retail Store")
    industry = st.selectbox("Industry", ["Retail", "Healthcare", "Manufacturing", "Restaurant", "IT Services"])
    
    col_rev, col_exp, col_cash = st.columns(3)
    with col_rev:
        revenue = st.number_input("Monthly Revenue (₹)", value=500000, step=10000)
    with col_exp:
        expenses = st.number_input("Monthly Expenses (₹)", value=420000, step=10000)
    with col_cash:
        cash_in_bank = st.number_input("Cash in Bank (₹)", value=600000, step=10000)
        
    target_margin = st.number_input("Target Margin (%)", value=20.0, step=1.0)
    st.markdown("</div>", unsafe_allow_html=True)

with col2:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.markdown("<h3>🎯 The Ask</h3>", unsafe_allow_html=True)
    question = st.text_area("What should BCOS investigate?", 
                            "My margin is below target. What should I do to fix it? Is a loan a good idea?",
                            height=150)
    
    if st.button("🚀 Run Advisory Cycle", use_container_width=True):
        st.session_state.is_running = True
        st.session_state.workspace = None
    st.markdown("</div>", unsafe_allow_html=True)

# ── SCREEN 2 & 3: RUNNING & RESULTS ───────────────────────────────────────────

if st.session_state.is_running:
    
    st.markdown("---")
    st.markdown("<h2>⚡ Cognitive Engine Live Log</h2>", unsafe_allow_html=True)
    
    # Progress visualization container
    log_container = st.empty()
    bus = get_event_bus()
    
    # We will simulate the live log by capturing events
    logs: List[str] = []
    
    def ui_event_logger(payload):
        event = payload.get("_event")
        msg = f"✅ [{event}]"
        
        if event == "STATE_CHANGE":
            msg = f"🔄 [STATE] Transitioning to: {payload.get('to', '').upper()}"
        elif event == "HYPOTHESES_READY":
            msg = f"💡 [THINKING] Generated {payload.get('count')} root-cause hypotheses"
        elif event == "DEBATE_PERSONA":
            msg = f"🗣️ [DEBATE] {payload.get('persona')} is analyzing the evidence..."
        elif event == "CONFIDENCE_UPDATE":
            msg = f"📈 [REFLECTION] Current confidence score: {payload.get('confidence')}%"
        elif event == "GOVERNANCE_FAIL":
            msg = f"🔴 [GOVERNANCE] Blocked: {payload.get('reason')}"
        elif event == "GEMMA_PARSE_FAIL":
            msg = "⚠️ [ERROR] Model output parsing failed, retrying..."
            
        logs.append(msg)
        
        # Format the log display
        log_html = "<div class='glass-card' style='max-height: 300px; overflow-y: auto; font-family: monospace;'>"
        for l in logs[-10:]:  # Show last 10
            log_html += f"<div style='margin-bottom: 8px;'>{l}</div>"
        log_html += "</div>"
        
        log_container.markdown(log_html, unsafe_allow_html=True)
    
    # Subscribe UI to bus (only once per session — prevents duplicate handlers on Streamlit rerun)
    if not st.session_state.bus_subscribed:
        bus.subscribe("STATE_CHANGE", ui_event_logger)
        bus.subscribe("HYPOTHESES_READY", ui_event_logger)
        bus.subscribe("DEBATE_PERSONA", ui_event_logger)
        bus.subscribe("CONFIDENCE_UPDATE", ui_event_logger)
        bus.subscribe("GOVERNANCE_FAIL", ui_event_logger)
        bus.subscribe("GEMMA_PARSE_FAIL", ui_event_logger)
        bus.subscribe("CYCLE_COMPLETE", ui_event_logger)
        st.session_state.bus_subscribed = True

    with st.spinner("BCOS is thinking..."):
        # Run the cycle
        ws = execute_advisory_cycle(
            question=question,
            revenue=revenue,
            expenses=expenses,
            cash=cash_in_bank,
            target_margin=target_margin,
            business_name=business_name,
            industry=industry
        )
        st.session_state.workspace = ws
        st.session_state.is_running = False

# ── RENDER FINAL WORKSPACE ────────────────────────────────────────────────────

if st.session_state.workspace:
    ws = st.session_state.workspace
    
    if ws["status"] == "failed":
        st.error(f"Cycle Failed: {ws.get('error')}")
    else:
        st.markdown("---")
        st.markdown("<h2>📊 Advisory Output</h2>", unsafe_allow_html=True)
        
        # Top KPI Row
        kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)
        
        with kpi1:
            st.markdown(f"""
            <div class='glass-card' style='text-align: center; padding: 16px;'>
                <div class='metric-label'>Confidence</div>
                <div class='metric-value' style='color: {"#34d399" if ws["confidence"] >= 80 else "#fbbf24"}'>{ws["confidence"]}%</div>
            </div>
            """, unsafe_allow_html=True)
            
        with kpi2:
            gov_color = "#34d399" if ws["governance_passed"] else "#f87171"
            gov_text = "PASSED" if ws["governance_passed"] else "FAILED"
            st.markdown(f"""
            <div class='glass-card' style='text-align: center; padding: 16px;'>
                <div class='metric-label'>Governance</div>
                <div class='metric-value' style='color: {gov_color}'>{gov_text}</div>
            </div>
            """, unsafe_allow_html=True)

        with kpi3:
            st.markdown(f"""
            <div class='glass-card' style='text-align: center; padding: 16px;'>
                <div class='metric-label'>Goal Gap</div>
                <div class='metric-value' style='color: #f87171'>{ws["goal_gap"]}%</div>
            </div>
            """, unsafe_allow_html=True)
            
        with kpi4:
            st.markdown(f"""
            <div class='glass-card' style='text-align: center; padding: 16px;'>
                <div class='metric-label'>Reflection Loops</div>
                <div class='metric-value'>{ws["loop_count"]}</div>
            </div>
            """, unsafe_allow_html=True)

        with kpi5:
            runway = ws.get("cash_runway_months", 999)
            runway_str = f"{runway}m" if runway < 999 else "999+m"
            runway_color = "#34d399" if runway > 6 else ("#fbbf24" if runway > 3 else "#f87171")
            st.markdown(f"""
            <div class='glass-card' style='text-align: center; padding: 16px;'>
                <div class='metric-label'>Cash Runway</div>
                <div class='metric-value' style='color: {runway_color}'>{runway_str}</div>
            </div>
            """, unsafe_allow_html=True)
            
        # v1.5 Safety Alerts
        if ws.get("yellow_alerts"):
            st.markdown("<div class='glass-card' style='border-color: #fbbf24; background: rgba(251, 191, 36, 0.1);'>", unsafe_allow_html=True)
            st.markdown("<h3 style='color: #fbbf24 !important;'>⚠️ Safety & Early Warnings</h3>", unsafe_allow_html=True)
            for alert in ws["yellow_alerts"]:
                st.markdown(f"- **{alert}**")
            st.markdown("</div>", unsafe_allow_html=True)
            
        # Main Layout
        c1, c2 = st.columns([2, 1])
        
        with c1:
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.markdown("<h3>📋 Final Decision</h3>", unsafe_allow_html=True)
            st.write(ws["final_decision"])
            
            if ws["action_items"]:
                st.markdown("**Action Items:**")
                for action in ws["action_items"]:
                    st.markdown(f"- {action}")
            st.markdown("</div>", unsafe_allow_html=True)
            
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.markdown("<h3>🗣️ Committee Debate Summary</h3>", unsafe_allow_html=True)
            
            for persona, opinion in ws.get("committee_opinions", {}).items():
                p_class = f"persona-{persona.lower().replace(' ', '')}"
                st.markdown(f"""
                <div style='margin-bottom: 16px; padding-bottom: 16px; border-bottom: 1px solid rgba(255,255,255,0.1);'>
                    <span class='{p_class}' style='font-size: 1.1rem;'>{persona}</span> 
                    <span style='background: rgba(255,255,255,0.1); padding: 2px 8px; border-radius: 4px; margin-left: 8px; font-size: 0.8rem;'>{opinion.get('position', 'N/A')}</span>
                    <br/>
                    <i style='color: #94a3b8;'>"{opinion.get('reasoning', 'No reasoning provided.')}"</i>
                    <br/>
                    <b>Risk Flagged:</b> <span style='color: #f87171;'>{opinion.get('risk_flagged', 'None')}</span>
                </div>
                """, unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)
            
        with c2:
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.markdown("<h3>🧪 Hypotheses Tested</h3>", unsafe_allow_html=True)
            for h in ws.get("hypotheses", []):
                st.markdown(f"- {h.get('hypothesis', '')} *(P{h.get('priority', '?')} - {h.get('likelihood', '')})*")
            st.markdown("</div>", unsafe_allow_html=True)
            
            if not ws["governance_passed"]:
                st.markdown("<div class='glass-card' style='border-color: #f87171;'>", unsafe_allow_html=True)
                st.markdown("<h3 style='color: #f87171 !important;'>🚨 Governance Failures</h3>", unsafe_allow_html=True)
                for f in ws["governance_failures"]:
                    st.markdown(f"- {f}")
                st.markdown("</div>", unsafe_allow_html=True)

            if ws.get("stress_tests"):
                st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                st.markdown("<h3>🛡️ Stress Tests</h3>", unsafe_allow_html=True)
                for test in ws["stress_tests"]:
                    icon = "✅" if test["result"] == "PASS" else "❌"
                    st.markdown(f"{icon} {test['scenario']}")
                st.markdown("</div>", unsafe_allow_html=True)

            with st.expander("🔍 View Raw Reasoning Trace JSON"):
                st.json(ws.get("reasoning_trace", {}))
                
        # Approval Actions
        st.markdown("---")
        ac1, ac2, ac3, _ = st.columns([1, 1, 1, 3])
        memory_mgr = get_memory_manager()
        with ac1:
            if st.button("✅ Approve Plan", use_container_width=True):
                memory_mgr.log_decision(ws, owner_approved=True)
                st.success("🎉 Plan Approved! The decision has been permanently logged to the Long-Term Memory.")
        with ac2:
            if st.button("❌ Reject", use_container_width=True):
                memory_mgr.log_decision(ws, owner_approved=False)
                st.warning("🔴 Plan Rejected. BCOS has logged this feedback to adjust future expert committee weights.")
        with ac3:
            if st.button("📄 Export PDF", use_container_width=True):
                st.info("ℹ️ PDF Export is a premium feature that will be unlocked in the v2.0 Enterprise version.")
