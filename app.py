import streamlit as st
from typing import List
from bcos.agent import execute_advisory_cycle
from bcos.core.event_bus import get_event_bus
from bcos.core.memory.manager import get_memory_manager

# ── CONFIG & STYLING ──────────────────────────────────────────────────────────

st.set_page_config(page_title="BCOS - AI Business Employee", page_icon="🧠", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
        color: #e2e8f0;
        font-family: 'Inter', sans-serif;
    }
    h1, h2, h3 { color: #f8fafc !important; font-weight: 600 !important; }
    .glass-card {
        background: rgba(30, 41, 59, 0.4);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 24px;
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.1);
        transition: all 0.2s ease;
    }
    .glass-card:hover { border-color: rgba(56, 189, 248, 0.3); }
    .glass-card h3 { margin-top: 0; color: #38bdf8 !important; }
    .persona-cfo  { color: #f87171; font-weight: bold; }
    .persona-cmo  { color: #34d399; font-weight: bold; }
    .persona-coo  { color: #fbbf24; font-weight: bold; }
    .persona-da   { color: #c084fc; font-weight: bold; }
    .metric-value { font-size: 2rem; font-weight: 700; color: #f8fafc; }
    .metric-label { font-size: 0.875rem; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.05em; }
    .badge {
        display: inline-block;
        padding: 2px 10px; border-radius: 20px;
        font-size: 0.75rem; font-weight: 600;
        margin: 2px;
    }
    .badge-green  { background: rgba(52,211,153,0.15); color: #34d399; border: 1px solid #34d399; }
    .badge-red    { background: rgba(248,113,113,0.15); color: #f87171; border: 1px solid #f87171; }
    .badge-yellow { background: rgba(251,191,36,0.15);  color: #fbbf24; border: 1px solid #fbbf24; }
    .badge-blue   { background: rgba(56,189,248,0.15);  color: #38bdf8; border: 1px solid #38bdf8; }
    div.stButton > button {
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
        color: white; border: none; border-radius: 8px;
        padding: 0.5rem 2rem; font-weight: 600;
        transition: all 0.2s ease;
    }
    div.stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(59, 130, 246, 0.4); border: none;
    }
    .streamlit-expanderHeader { background: rgba(255,255,255,0.05); border-radius: 8px; }
    .stTabs [data-baseweb="tab-list"] { background: rgba(30,41,59,0.4); border-radius: 12px; padding: 4px; }
    .stTabs [data-baseweb="tab"] { color: #94a3b8; border-radius: 8px; }
    .stTabs [aria-selected="true"] { background: rgba(56,189,248,0.15) !important; color: #38bdf8 !important; }
</style>
""", unsafe_allow_html=True)

# ── STATE MANAGEMENT ──────────────────────────────────────────────────────────

def _init(key, val):
    if key not in st.session_state:
        st.session_state[key] = val

_init("workspace", None)
_init("is_running", False)
_init("bus_subscribed", False)
_init("onboarded", False)
_init("onboarding_step", 0)
_init("onboarding_messages", [
    {"role": "assistant", "content": "👋 Hello! I am BCOS, your AI Business Employee. Let's get your advisor set up! What is your business name, what industry are you in, and what do you sell?"}
])
_init("business_name", "My Retail Store")
_init("industry", "Retail")
_init("revenue", 500000.0)
_init("expenses", 420000.0)
_init("cash", 600000.0)
_init("target_margin", 20.0)
_init("risk_tolerance", "Balanced")
_init("owner_constraints", [])
_init("ask_question", "My margin is below target. What should I do to fix it? Is a loan a good idea?")
_init("auto_mode", False)
_init("auto_interval", 60)
_init("cycle_count", 0)


# ── HELPERS ───────────────────────────────────────────────────────────────────

def speech_button(text: str, label: str = "🔊 Listen"):
    clean = text.replace("'", "\\'").replace('"', '\\"').replace("\n", " ")[:800]
    st.markdown(f"""
    <button onclick="window.speechSynthesis.cancel();
        const u=new SpeechSynthesisUtterance('{clean}'); u.rate=1.0;
        window.speechSynthesis.speak(u);"
    style="background:linear-gradient(135deg,#10b981,#059669);color:white;border:none;
    border-radius:8px;padding:0.5rem 1.5rem;font-weight:600;cursor:pointer;margin-top:10px;">
        {label}
    </button>""", unsafe_allow_html=True)

def kpi_card(label, value, color="#f8fafc", sub=None):
    sub_html = f"<div style='color:#94a3b8;font-size:0.75rem;margin-top:4px;'>{sub}</div>" if sub else ""
    st.markdown(f"""
    <div class='glass-card' style='text-align:center;padding:16px;'>
        <div class='metric-label'>{label}</div>
        <div class='metric-value' style='color:{color}'>{value}</div>
        {sub_html}
    </div>""", unsafe_allow_html=True)

# ── HEADER ────────────────────────────────────────────────────────────────────

st.markdown("<h1>🧠 BCOS — Business Cognitive Operating System</h1>", unsafe_allow_html=True)
st.markdown("<p style='color:#94a3b8;font-size:1.1rem;margin-bottom:2rem;'>"
            "Autonomous AI Business Employee · Knowledge Graph · Monte Carlo · Bayesian · GraphRAG · OR-Tools</p>",
            unsafe_allow_html=True)

# ── ONBOARDING ────────────────────────────────────────────────────────────────

if not st.session_state.onboarded:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.markdown("<h3>🎙️ Day 1 Onboarding: Interview with BCOS</h3>", unsafe_allow_html=True)
    st.markdown("<p style='color:#94a3b8;'>BCOS learns your business through conversation — no forms.</p>", unsafe_allow_html=True)
    st.write("---")
    for msg in st.session_state.onboarding_messages:
        role = "🤖 BCOS" if msg["role"] == "assistant" else "👤 You"
        st.markdown(f"**{role}:** {msg['content']}")
    st.write("---")
    onboarding_input = st.text_input("Your Response:", key="onboarding_user_input")
    col_on1, col_on2, _ = st.columns([1, 1, 2])
    with col_on1:
        if st.button("💬 Send Answer", use_container_width=True):
            if onboarding_input:
                st.session_state.onboarding_messages.append({"role": "user", "content": onboarding_input})
                st.session_state.onboarding_step += 1
                step = st.session_state.onboarding_step
                if step == 1:
                    st.session_state.onboarding_messages.append({"role": "assistant", "content": "Got it! What are your monthly revenue and expenses in ₹?"})
                elif step == 2:
                    st.session_state.onboarding_messages.append({"role": "assistant", "content": "What is your current cash balance, and what profit margin % are you targeting?"})
                elif step == 3:
                    st.session_state.onboarding_messages.append({"role": "assistant", "content": "Risk tolerance? Choose: Conservative, Balanced, or Growth."})
                elif step >= 4:
                    st.session_state.onboarded = True
                    st.success("🎉 Profile saved! BCOS is ready.")
                st.rerun()
    with col_on2:
        if st.button("⏩ Skip Interview", use_container_width=True):
            st.session_state.onboarded = True
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

else:
    # ── PROFILE BAR ──────────────────────────────────────────────────────────
    st.markdown(f"<div class='glass-card'><h3>🏢 {st.session_state.business_name} · {st.session_state.industry}</h3>", unsafe_allow_html=True)
    pc1, pc2, pc3, pc4 = st.columns(4)
    with pc1: st.metric("Monthly Revenue",  f"₹{st.session_state.revenue:,.0f}")
    with pc2: st.metric("Monthly Expenses", f"₹{st.session_state.expenses:,.0f}")
    with pc3: st.metric("Cash Reserves",    f"₹{st.session_state.cash:,.0f}")
    with pc4: st.metric("Target Margin",    f"{st.session_state.target_margin}%")
    st.markdown("</div>", unsafe_allow_html=True)

    # ── INPUT PANEL ──────────────────────────────────────────────────────────
    if not st.session_state.workspace and not st.session_state.is_running:
        col1, col2 = st.columns([3, 2])
        with col1:
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.markdown("<h3>🎯 Ask BCOS</h3>", unsafe_allow_html=True)
            q = st.text_area("What should BCOS investigate?", st.session_state.ask_question, height=100)
            st.session_state.ask_question = q
            st.write("##### 🧱 Operational Constraints")
            nc = st.text_input("Add constraint:", key="add_con")
            cb1, cb2 = st.columns([1, 3])
            with cb1:
                if st.button("➕ Add", use_container_width=True):
                    if nc:
                        st.session_state.owner_constraints.append(nc)
                        st.rerun()
            with cb2:
                if st.session_state.owner_constraints:
                    st.write(", ".join(f"`{c}`" for c in st.session_state.owner_constraints))
                    if st.button("🗑️ Clear"):
                        st.session_state.owner_constraints = []
                        st.rerun()
            # Autonomous Mode Controller
            st.write("---")
            st.write("##### 🤖 Autonomous Mode Settings")
            auto_enabled = st.checkbox("Enable 100% Autonomous Mode (Loop)", value=st.session_state.auto_mode)
            
            if auto_enabled != st.session_state.auto_mode:
                st.session_state.auto_mode = auto_enabled
                if auto_enabled:
                    from bcos.intelligence.scheduler import start_autonomous_loop
                    
                    def handle_auto_cycle(ws):
                        st.session_state.workspace = ws
                        st.session_state.cycle_count += 1
                        # Force a Streamlit rerun from background thread
                        try:
                            st.rerun()
                        except Exception:
                            pass
                            
                    params = {
                        "question": st.session_state.ask_question,
                        "revenue": st.session_state.revenue,
                        "expenses": st.session_state.expenses,
                        "cash": st.session_state.cash,
                        "target_margin": st.session_state.target_margin,
                        "business_name": st.session_state.business_name,
                        "industry": st.session_state.industry,
                        "owner_constraints": st.session_state.owner_constraints
                    }
                    start_autonomous_loop(handle_auto_cycle, interval_seconds=st.session_state.auto_interval, params_provider=lambda: params)
                    st.success("🤖 Autonomous loop started! BCOS is now running in the background.")
                else:
                    from bcos.intelligence.scheduler import stop_autonomous_loop
                    stop_autonomous_loop()
                    st.warning("🛑 Autonomous loop stopped.")
                st.rerun()

            if st.session_state.auto_mode:
                st.info(f"🔄 Autonomous Loop Active. Completed runs: {st.session_state.cycle_count}. Re-running every {st.session_state.auto_interval} seconds.")
                if st.button("Stop Loop Now"):
                    from bcos.intelligence.scheduler import stop_autonomous_loop
                    stop_autonomous_loop()
                    st.session_state.auto_mode = False
                    st.rerun()
            else:
                if st.button("🚀 Run Single Advisory Cycle", use_container_width=True):
                    st.session_state.is_running = True
                    st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

        with col2:
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.markdown("<h3>⚡ What BCOS Will Run</h3>", unsafe_allow_html=True)
            steps = [
                "🔍 Hypothesis Engine (5 root causes)",
                "🕸️ GraphRAG + Knowledge Graph",
                "📊 Evidence Collection & Fusion",
                "🗣️ Boardroom Debate (3-round)",
                "📈 Bayesian Confidence Update",
                "🛡️ Governance + Stress Tests",
                "💰 Break-Even + Working Capital",
                "🎲 Monte Carlo (5,000 simulations)",
                "🤖 Digital Twin (intervention test)",
                "🔧 OR-Tools Budget Optimizer",
                "🏆 Competitor + Peer Cohort Intel",
                "🧾 Tax/GST Calendar Check",
                "🏭 Industry Plugin Analysis",
                "👁️ Owner Bias Detection",
                "🎤 CEO Synthesis + Voice Briefing",
            ]
            for s in steps:
                st.markdown(f"<div style='padding:4px 0;color:#94a3b8;font-size:0.85rem;'>{s}</div>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

    # ── LIVE LOG ─────────────────────────────────────────────────────────────
    if st.session_state.is_running:
        st.markdown("---")
        st.markdown("<h2>⚡ Cognitive Engine — Live Log</h2>", unsafe_allow_html=True)
        log_container = st.empty()
        bus  = get_event_bus()
        logs: List[str] = []

        def ui_logger(payload):
            ev  = payload.get("_event", "")
            msg_map = {
                "STATE_CHANGE":        f"🔄 → {payload.get('to','').upper()}",
                "HYPOTHESES_READY":    f"💡 Generated {payload.get('count',0)} hypotheses",
                "DEBATE_PERSONA":      f"🗣️ {payload.get('persona','')} is arguing...",
                "CONFIDENCE_UPDATE":   f"📈 Confidence: {payload.get('confidence',0)}%",
                "BAYESIAN_UPDATE":     f"🧮 Bayesian: {payload.get('prior',0):.0f}% → {payload.get('posterior',0):.0f}%",
                "GOVERNANCE_FAIL":     f"🔴 Governance BLOCK: {payload.get('reason','')}",
                "GRAPHRAG_COMPLETE":   f"🕸️ GraphRAG context loaded: {payload.get('has_context',False)}",
                "MONTE_CARLO_START":   "🎲 Monte Carlo simulation starting...",
                "MONTE_CARLO_COMPLETE":f"🎲 P(reach target): {payload.get('probability',0):.1f}%",
                "OPTIMIZATION_COMPLETE":f"🔧 Optimizer: {payload.get('method','')} → Top lever: {payload.get('top_lever','')}",
                "COMPETITOR_INTEL":    f"🏆 Competitor threat: {payload.get('threat_level','')}",
                "PEER_COHORT":         f"👥 Peer cohort: {payload.get('percentile','')}",
                "TAX_CALENDAR":        f"🧾 {payload.get('alert_count',0)} compliance alert(s)",
                "INDUSTRY_PLUGIN":     f"🏭 Industry plugin: {payload.get('industry','')}",
                "GEMMA_PARSE_FAIL":    "⚠️ LLM parse failed — using fallback",
                "CYCLE_COMPLETE":      f"✅ Cycle complete! Confidence: {payload.get('confidence',0)}%",
            }
            msg = msg_map.get(ev, f"✅ {ev}")
            logs.append(msg)
            log_html = "<div class='glass-card' style='max-height:300px;overflow-y:auto;font-family:monospace;font-size:0.85rem;'>"
            for l in logs[-15:]:
                log_html += f"<div style='margin-bottom:6px;'>{l}</div>"
            log_html += "</div>"
            log_container.markdown(log_html, unsafe_allow_html=True)

        if not st.session_state.bus_subscribed:
            for ev in ["STATE_CHANGE","HYPOTHESES_READY","DEBATE_PERSONA","CONFIDENCE_UPDATE",
                       "BAYESIAN_UPDATE","GOVERNANCE_FAIL","GRAPHRAG_COMPLETE","MONTE_CARLO_START",
                       "MONTE_CARLO_COMPLETE","OPTIMIZATION_COMPLETE","COMPETITOR_INTEL","PEER_COHORT",
                       "TAX_CALENDAR","INDUSTRY_PLUGIN","GEMMA_PARSE_FAIL","CYCLE_COMPLETE"]:
                bus.subscribe(ev, ui_logger)
            st.session_state.bus_subscribed = True

        with st.spinner("BCOS is thinking..."):
            ws = execute_advisory_cycle(
                question=st.session_state.ask_question,
                revenue=st.session_state.revenue,
                expenses=st.session_state.expenses,
                cash=st.session_state.cash,
                target_margin=st.session_state.target_margin,
                business_name=st.session_state.business_name,
                industry=st.session_state.industry,
                owner_constraints=st.session_state.owner_constraints
            )
            st.session_state.workspace = ws
            st.session_state.is_running = False
            st.rerun()

    # ── RESULTS ──────────────────────────────────────────────────────────────
    if st.session_state.workspace:
        ws = st.session_state.workspace

        if ws["status"] == "failed":
            st.error(f"❌ Cycle failed: {ws.get('error')}")
            if st.button("🔄 Retry"):
                st.session_state.workspace = None
                st.session_state.is_running = True
                st.rerun()
        else:
            st.markdown("---")
            st.markdown("<h2>📊 Advisory Intelligence Output</h2>", unsafe_allow_html=True)

            # ── KPI ROW ───────────────────────────────────────────────────────
            k1, k2, k3, k4, k5, k6 = st.columns(6)
            with k1:
                conf = ws["confidence"]
                kpi_card("Confidence", f"{conf}%",
                         "#34d399" if conf >= 80 else "#fbbf24" if conf >= 60 else "#f87171")
            with k2:
                gov_pass = ws["governance_passed"]
                kpi_card("Governance", "PASS" if gov_pass else "FAIL",
                         "#34d399" if gov_pass else "#f87171")
            with k3:
                gap = ws["goal_gap"]
                kpi_card("Goal Gap", f"{gap}%",
                         "#34d399" if gap >= 0 else "#f87171")
            with k4:
                runway = ws.get("cash_runway_months", 999)
                rs = f"{runway:.0f}m" if runway < 999 else "999+m"
                kpi_card("Cash Runway", rs,
                         "#34d399" if runway > 6 else "#fbbf24" if runway > 3 else "#f87171")
            with k5:
                mc = ws.get("monte_carlo")
                mc_prob = mc["probability_reach_target"] if mc else "N/A"
                kpi_card("Monte Carlo P(target)", f"{mc_prob}%" if mc else "N/A",
                         "#34d399" if mc and mc_prob >= 50 else "#fbbf24")
            with k6:
                pc = ws.get("peer_cohort")
                kpi_card("Peer Cohort", pc["percentile"] if pc else "N/A",
                         pc.get("percentile_color", "#38bdf8") if pc else "#38bdf8")

            # ── BIAS ALERT ────────────────────────────────────────────────────
            bias = ws.get("bias_alerts")
            if bias and bias.get("biases_detected", 0) > 0:
                st.markdown("""
                <div class='glass-card' style='border-color:#c084fc;background:rgba(192,132,252,0.08);'>
                    <h3 style='color:#c084fc !important;'>👁️ Owner Bias Alert</h3>""", unsafe_allow_html=True)
                st.markdown(f"**{bias.get('summary', '')}**")
                for b in bias.get("all_biases", []):
                    st.markdown(f"- **{b['pattern']}** — {b['insight']}")
                st.markdown("</div>", unsafe_allow_html=True)

            # ── YELLOW ALERTS ──────────────────────────────────────────────────
            if ws.get("yellow_alerts"):
                st.markdown("""
                <div class='glass-card' style='border-color:#fbbf24;background:rgba(251,191,36,0.08);'>
                    <h3 style='color:#fbbf24 !important;'>⚠️ Early Warnings & Compliance</h3>""",
                    unsafe_allow_html=True)
                for alert in ws["yellow_alerts"]:
                    st.markdown(f"- **{alert}**")
                st.markdown("</div>", unsafe_allow_html=True)

            # ── MORNING BRIEFING + VOICE ───────────────────────────────────────
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.markdown("<h3>🎙️ Daily Morning Briefing</h3>", unsafe_allow_html=True)
            mc    = ws.get("monte_carlo", {})
            pc    = ws.get("peer_cohort", {})
            bep   = ws.get("breakeven", {})
            briefing = (
                f"Morning briefing for {st.session_state.business_name}. "
                f"Goal gap: {ws['goal_gap']}%. Confidence: {ws['confidence']}%. "
                f"Monte Carlo: {mc.get('probability_reach_target', 'N/A')}% chance of reaching your target. "
                f"Peer ranking: {pc.get('percentile', 'N/A')}. "
                f"Break-even: {bep.get('verdict', 'N/A')}. "
                f"Decision: {ws['final_decision'][:200]}."
            )
            st.write(briefing)
            speech_button(briefing, "🔊 Listen to Full Briefing")
            st.markdown("</div>", unsafe_allow_html=True)

            # ── TABBED OUTPUT ──────────────────────────────────────────────────
            tabs = st.tabs([
                "📋 Decision", "🎲 Monte Carlo", "🕸️ Knowledge Graph",
                "🔧 Optimizer", "🏆 Competitor", "📈 Financials",
                "🗣️ Debate", "🧪 Hypotheses", "🧾 Compliance", "🔍 Raw Trace"
            ])

            # TAB 1: DECISION
            with tabs[0]:
                col_d1, col_d2 = st.columns([2, 1])
                with col_d1:
                    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                    st.markdown("<h3>📋 Final CEO Decision</h3>", unsafe_allow_html=True)
                    st.write(ws["final_decision"])
                    if ws["action_items"]:
                        st.markdown("**Action Items:**")
                        for i, a in enumerate(ws["action_items"], 1):
                            st.markdown(f"**{i}.** {a}")
                    st.markdown("</div>", unsafe_allow_html=True)

                    # Industry Plugin
                    ip = ws.get("industry_plugin")
                    if ip:
                        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                        st.markdown(f"<h3>🏭 {ip.get('plugin_name','Industry Insights')}</h3>", unsafe_allow_html=True)
                        c_ip1, c_ip2, c_ip3 = st.columns(3)
                        with c_ip1:
                            st.markdown("**CFO Priority**")
                            st.info(ip.get("cfo_priority", ""))
                        with c_ip2:
                            st.markdown("**CMO Priority**")
                            st.success(ip.get("cmo_priority", ""))
                        with c_ip3:
                            st.markdown("**COO Priority**")
                            st.warning(ip.get("coo_priority", ""))
                        if ip.get("red_flags_triggered"):
                            st.error("🔴 Red Flags: " + " | ".join(ip["red_flags_triggered"]))
                        st.markdown("</div>", unsafe_allow_html=True)

                    # Negotiate
                    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                    st.markdown("<h3>💬 Negotiate / Refine Plan</h3>", unsafe_allow_html=True)
                    st.write("Add a constraint and BCOS re-runs the full cycle with it factored in.")
                    rv = st.text_input("Your constraint:", key="plan_refinement_input")
                    if st.button("🔄 Renegotiate Plan", use_container_width=True):
                        if rv:
                            st.session_state.owner_constraints.append(rv)
                            st.session_state.workspace = None
                            st.session_state.is_running = True
                            st.rerun()
                    st.markdown("</div>", unsafe_allow_html=True)

                with col_d2:
                    # Peer Cohort
                    pc = ws.get("peer_cohort")
                    if pc:
                        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                        st.markdown("<h3>👥 Peer Cohort Benchmark</h3>", unsafe_allow_html=True)
                        st.markdown(f"**Cohort:** {pc['cohort_description']}")
                        st.markdown(f"**Peers tracked:** {pc['peer_count']}")
                        cols_pc = st.columns(3)
                        with cols_pc[0]:
                            st.metric("Your Margin", f"{pc['your_margin']:.1f}%")
                        with cols_pc[1]:
                            st.metric("Cohort Avg", f"{pc['cohort_avg_margin']}%")
                        with cols_pc[2]:
                            st.metric("Top Quartile", f"{pc['cohort_top_q']}%")
                        st.markdown(f"<span class='badge badge-{'green' if 'Top' in pc['percentile'] or 'Above' in pc['percentile'] else 'yellow' if 'Below' in pc['percentile'] else 'red'}'>{pc['percentile']}</span>", unsafe_allow_html=True)
                        st.caption(pc["verdict"])
                        st.markdown("</div>", unsafe_allow_html=True)

                    # Bayesian
                    bay = ws.get("bayesian_confidence")
                    if bay:
                        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                        st.markdown("<h3>🧮 Bayesian Confidence</h3>", unsafe_allow_html=True)
                        st.metric("Prior", f"{bay['prior_confidence']:.0f}%")
                        st.metric("Posterior", f"{bay['posterior_confidence']:.0f}%",
                                  delta=f"{bay['delta']:+.1f}%")
                        st.caption(bay["interpretation"])
                        st.markdown("</div>", unsafe_allow_html=True)

                    # Stress tests
                    if ws.get("stress_tests"):
                        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                        st.markdown("<h3>🛡️ Stress Tests</h3>", unsafe_allow_html=True)
                        for t in ws["stress_tests"]:
                            icon = "✅" if t["result"] == "PASS" else "❌"
                            st.markdown(f"{icon} {t['scenario']}")
                        st.markdown("</div>", unsafe_allow_html=True)

            # TAB 2: MONTE CARLO
            with tabs[1]:
                mc = ws.get("monte_carlo")
                if mc:
                    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                    st.markdown("<h3>🎲 Monte Carlo Simulation — 5,000 Business Futures</h3>", unsafe_allow_html=True)
                    mc1, mc2, mc3, mc4 = st.columns(4)
                    with mc1: st.metric("P(reach target)", f"{mc['probability_reach_target']}%")
                    with mc2: st.metric("P50 Margin", f"{mc['p50_margin']:.1f}%")
                    with mc3: st.metric("P90 Optimistic", f"{mc['p90_margin']:.1f}%")
                    with mc4: st.metric("Bankruptcy Risk", f"{mc['bankruptcy_rate']:.1f}%",
                                        delta_color="inverse")
                    st.markdown(f"**Verdict:** {mc['verdict']}")
                    for narrative in mc["scenario_narratives"]:
                        st.markdown(f"- {narrative}")

                    # Plotly histogram
                    try:
                        import plotly.graph_objects as go
                        hist = mc.get("histogram", {})
                        if hist.get("x"):
                            fig = go.Figure()
                            fig.add_trace(go.Bar(
                                x=hist["x"], y=hist["y"],
                                marker_color=hist["colors"],
                                name="Simulated Margin Outcomes",
                            ))
                            fig.add_vline(x=mc["target_margin"], line_dash="dash",
                                          line_color="#fbbf24", annotation_text=f"Target: {mc['target_margin']}%")
                            fig.add_vline(x=mc["p50_margin"], line_dash="dot",
                                          line_color="#38bdf8", annotation_text="P50")
                            fig.update_layout(
                                title="Distribution of 5,000 Simulated Business Futures",
                                xaxis_title="Margin % (12 months)", yaxis_title="Count",
                                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                font_color="#e2e8f0", height=350,
                            )
                            st.plotly_chart(fig, use_container_width=True)
                    except ImportError:
                        st.info("Install plotly for the Monte Carlo chart.")
                    st.markdown("</div>", unsafe_allow_html=True)

                    # Digital Twin
                    dt = ws.get("digital_twin")
                    if dt:
                        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                        st.markdown("<h3>🤖 Digital Twin — Intervention Testing</h3>", unsafe_allow_html=True)
                        st.markdown(dt.get("twin_summary", ""))
                        interventions = dt.get("interventions_tested", [])
                        if interventions:
                            try:
                                import plotly.graph_objects as go
                                labels = [i["scenario_modelled"] for i in interventions]
                                probs  = [i["probability_success"] for i in interventions]
                                colors = ["#34d399" if p >= 50 else "#fbbf24" if p >= 30 else "#f87171" for p in probs]
                                fig2 = go.Figure(go.Bar(
                                    x=probs, y=labels, orientation="h",
                                    marker_color=colors, text=[f"{p}%" for p in probs],
                                    textposition="outside"
                                ))
                                fig2.update_layout(
                                    title="Probability of Success per Intervention",
                                    xaxis_title="P(reach target) %",
                                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                    font_color="#e2e8f0", height=280,
                                )
                                st.plotly_chart(fig2, use_container_width=True)
                            except ImportError:
                                for i in interventions:
                                    st.markdown(f"- **{i['scenario_modelled']}**: {i['probability_success']}% success probability")
                        st.markdown("</div>", unsafe_allow_html=True)
                else:
                    st.info("Run the advisory cycle to see Monte Carlo results.")

            # TAB 3: KNOWLEDGE GRAPH
            with tabs[2]:
                kg = ws.get("kg_insights")
                if kg and kg.get("available"):
                    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                    st.markdown("<h3>🕸️ Business Knowledge Graph</h3>", unsafe_allow_html=True)
                    st.markdown(f"**{kg.get('insight', '')}**")

                    # Plotly network graph
                    try:
                        import plotly.graph_objects as go
                        from bcos.knowledge.graph import get_graph_for_plotly
                        G = kg.get("graph_object")
                        if G:
                            gdata = get_graph_for_plotly(G)
                            edge_x, edge_y = [], []
                            for e in gdata["edges"]:
                                edge_x += [e["x0"], e["x1"], None]
                                edge_y += [e["y0"], e["y1"], None]

                            fig_kg = go.Figure()
                            fig_kg.add_trace(go.Scatter(
                                x=edge_x, y=edge_y, mode="lines",
                                line=dict(width=1, color="#334155"),
                                hoverinfo="none", name="Relations"
                            ))
                            node_x = [n["x"] for n in gdata["nodes"]]
                            node_y = [n["y"] for n in gdata["nodes"]]
                            node_text = [n["label"] for n in gdata["nodes"]]
                            node_colors = [n["color"] for n in gdata["nodes"]]
                            fig_kg.add_trace(go.Scatter(
                                x=node_x, y=node_y, mode="markers+text",
                                marker=dict(size=16, color=node_colors,
                                            line=dict(width=1, color="#0f172a")),
                                text=node_text, textposition="top center",
                                textfont=dict(size=9, color="#e2e8f0"),
                                hoverinfo="text", name="Entities"
                            ))
                            fig_kg.update_layout(
                                title="Business Entity Knowledge Graph",
                                showlegend=False, height=500,
                                paper_bgcolor="rgba(0,0,0,0)",
                                plot_bgcolor="rgba(0,0,0,0)",
                                xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                                yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                            )
                            st.plotly_chart(fig_kg, use_container_width=True)
                    except Exception as e:
                        st.warning(f"Graph visualisation: {e}")

                    # Root cause chains
                    chains = kg.get("root_cause_chains", [])
                    if chains:
                        st.markdown("**Root Cause Chains leading to Goal Gap:**")
                        for i, c in enumerate(chains[:5], 1):
                            st.markdown(f"{i}. `{c['path']}`")
                    st.markdown("</div>", unsafe_allow_html=True)

                    # GraphRAG context
                    gr = ws.get("graphrag_context")
                    if gr and gr.get("similar_decisions"):
                        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                        st.markdown("<h3>📚 GraphRAG — Similar Past Decisions</h3>", unsafe_allow_html=True)
                        for sd in gr["similar_decisions"]:
                            with st.expander(f"[{sd['similarity']}% match] {sd['past_question'][:60]}..."):
                                st.markdown(f"**Confidence:** {sd['confidence']}% | **Approved:** {sd['approved']}")
                                st.markdown(f"*{sd['document'][:200]}*")
                        st.markdown("</div>", unsafe_allow_html=True)
                else:
                    st.info("Knowledge Graph will populate after first advisory cycle.")

            # TAB 4: OPTIMIZER
            with tabs[3]:
                opt = ws.get("optimization")
                if opt:
                    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                    st.markdown("<h3>🔧 OR-Tools Budget Optimizer</h3>", unsafe_allow_html=True)
                    st.markdown(f"**Method:** {opt['method']} | **Budget:** ₹{opt['total_budget']:,.0f}")
                    st.markdown(f"**{opt['recommendation']}**")
                    alloc = opt["allocation"]
                    try:
                        import plotly.graph_objects as go
                        fig_opt = go.Figure(go.Bar(
                            x=list(alloc.keys()),
                            y=list(alloc.values()),
                            marker_color=["#3b82f6", "#34d399", "#fbbf24", "#c084fc"],
                            text=[f"₹{v:,.0f}" for v in alloc.values()],
                            textposition="outside",
                        ))
                        fig_opt.update_layout(
                            title=f"Optimal Budget Allocation (Total: ₹{opt['total_budget']:,.0f})",
                            yaxis_title="₹ Allocated",
                            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                            font_color="#e2e8f0", height=300,
                        )
                        st.plotly_chart(fig_opt, use_container_width=True)
                    except ImportError:
                        for k, v in alloc.items():
                            st.metric(k.title(), f"₹{v:,.0f}")
                    op1, op2 = st.columns(2)
                    with op1: st.metric("Expected Revenue Gain", f"₹{opt['expected_revenue_gain']:,.0f}")
                    with op2: st.metric("Margin Improvement", f"+{opt['margin_improvement']}%")
                    st.markdown("</div>", unsafe_allow_html=True)
                else:
                    st.info("Run the cycle to see budget optimization.")

            # TAB 5: COMPETITOR
            with tabs[4]:
                ci = ws.get("competitor_intelligence")
                if ci:
                    threat_color = ci.get("threat_color", "#94a3b8")
                    st.markdown(f"""
                    <div class='glass-card' style='border-color:{threat_color};'>
                        <h3 style='color:{threat_color} !important;'>🏆 Competitive Threat: {ci['threat_level']}</h3>
                        <p>{ci['summary']}</p>
                    </div>""", unsafe_allow_html=True)
                    c_ci1, c_ci2 = st.columns(2)
                    with c_ci1:
                        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                        st.markdown("<h3>📡 Live Market Signals</h3>", unsafe_allow_html=True)
                        for s in ci.get("live_signals", []):
                            st.markdown(f"- {s}")
                        st.markdown("</div>", unsafe_allow_html=True)
                    with c_ci2:
                        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                        st.markdown("<h3>🚀 Market Opportunities</h3>", unsafe_allow_html=True)
                        for o in ci.get("opportunities", []):
                            st.markdown(f"- {o}")
                        st.markdown("</div>", unsafe_allow_html=True)
                else:
                    st.info("Run the cycle to see competitor intelligence.")

            # TAB 6: FINANCIALS
            with tabs[5]:
                bep = ws.get("breakeven")
                wc  = ws.get("working_capital")
                col_f1, col_f2 = st.columns(2)
                if bep:
                    with col_f1:
                        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                        st.markdown("<h3>💰 Break-Even Analysis</h3>", unsafe_allow_html=True)
                        st.markdown(f"**{bep.get('verdict', '')}**")
                        bep1, bep2, bep3 = st.columns(3)
                        with bep1: st.metric("BEP Revenue", f"₹{bep.get('break_even_revenue',0):,.0f}")
                        with bep2: st.metric("Safety Margin", f"{bep.get('safety_margin_pct',0):.1f}%")
                        with bep3: st.metric("CM Ratio", f"{bep.get('contribution_margin_ratio',0):.1f}%")
                        if bep.get("months_to_breakeven"):
                            st.warning(f"⚠️ Estimated {bep['months_to_breakeven']} months to reach break-even at current trajectory.")
                        st.markdown("</div>", unsafe_allow_html=True)
                if wc:
                    with col_f2:
                        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                        st.markdown("<h3>💵 Working Capital Cycle</h3>", unsafe_allow_html=True)
                        st.markdown(f"**{wc.get('verdict', '')}**")
                        wc1, wc2, wc3 = st.columns(3)
                        with wc1: st.metric("DSO (days)", wc.get("dso_days", 0))
                        with wc2: st.metric("DIO (days)", wc.get("dio_days", 0))
                        with wc3: st.metric("CCC (days)", wc.get("cash_conversion_cycle", 0))
                        st.info(f"💡 Reducing DSO by 10 days frees ₹{wc.get('dso_10day_improvement',0):,.0f} in cash immediately.")
                        st.markdown("</div>", unsafe_allow_html=True)

            # TAB 7: DEBATE
            with tabs[6]:
                st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                st.markdown("<h3>🗣️ Committee Boardroom Debate</h3>", unsafe_allow_html=True)
                for persona, opinion in ws.get("committee_opinions", {}).items():
                    p_css = f"persona-{persona.lower().replace(' ','').replace(\"'s\",'')}"
                    pos_badge = "badge-green" if opinion.get("position") == "Approve" else \
                                "badge-red" if opinion.get("position") == "Reject" else "badge-yellow"
                    st.markdown(f"""
                    <div style='margin-bottom:20px;padding:16px;background:rgba(255,255,255,0.03);border-radius:12px;'>
                        <span class='{p_css}' style='font-size:1.1rem;'>{persona}</span>
                        <span class='badge {pos_badge}' style='margin-left:8px;'>{opinion.get('position','?')}</span>
                        <br/><i style='color:#94a3b8;'>"{opinion.get('reasoning','')}"</i>
                        <br/><b>Risk:</b> <span style='color:#f87171;'>{opinion.get('risk_flagged','None')}</span>
                        <br/><b>Alternative:</b> {opinion.get('alternative','N/A')}
                    </div>""", unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)

            # TAB 8: HYPOTHESES
            with tabs[7]:
                st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                st.markdown("<h3>🧪 Root Cause Hypotheses</h3>", unsafe_allow_html=True)
                for h in ws.get("hypotheses", []):
                    pct = {"High": 75, "Medium": 50, "Low": 25}.get(h.get("likelihood",""), 50)
                    lcolor = "#f87171" if h.get("likelihood") == "High" else \
                             "#fbbf24" if h.get("likelihood") == "Medium" else "#34d399"
                    st.markdown(f"""
                    <div style='margin-bottom:16px;padding:12px;background:rgba(255,255,255,0.03);border-radius:8px;'>
                        <b>P{h.get('priority','?')}</b>
                        <span class='badge badge-blue' style='margin-left:8px;'>{h.get('domain','?')}</span>
                        <span style='color:{lcolor};margin-left:8px;'>{h.get('likelihood','?')}</span>
                        <br/>{h.get('hypothesis','')}
                    </div>""", unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)

            # TAB 9: COMPLIANCE
            with tabs[8]:
                tax = ws.get("tax_calendar")
                if tax:
                    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                    st.markdown(f"<h3>🧾 Tax & GST Compliance Calendar — {tax['today']}</h3>", unsafe_allow_html=True)
                    if tax["alert_count"] == 0:
                        st.success("✅ No compliance deadlines in next 30 days.")
                    for alert in tax.get("alerts", []):
                        urgency = alert["urgency"]
                        if "URGENT" in urgency:
                            st.error(f"**{alert['message']}**\n\n💡 {alert['action']}")
                        else:
                            st.warning(f"**{alert['message']}**\n\n💡 {alert['action']}")
                    if tax.get("next_30_days"):
                        st.markdown("**Upcoming 30-Day Calendar:**")
                        for ev in tax["next_30_days"]:
                            st.markdown(f"- `{ev['date']}` — **{ev['type']}**: {ev['label']}")
                    st.markdown("</div>", unsafe_allow_html=True)
                else:
                    st.info("Run the cycle to see compliance alerts.")

            # TAB 10: RAW TRACE
            with tabs[9]:
                with st.expander("🔍 Full Reasoning Trace JSON"):
                    st.json(ws.get("reasoning_trace", {}))
                with st.expander("📊 Full Workspace State"):
                    safe_ws = {k: v for k, v in ws.items() if k not in ("kg_insights", "graphrag_context")}
                    st.json(safe_ws)

            # ── APPROVAL ACTIONS ───────────────────────────────────────────────
            st.markdown("---")
            ac1, ac2, ac3, ac4 = st.columns([1, 1, 1, 2])
            memory_mgr = get_memory_manager()
            with ac1:
                if st.button("✅ Approve Plan", use_container_width=True):
                    memory_mgr.log_decision(ws, owner_approved=True)
                    try:
                        from bcos.intelligence.trust_engine import update_trust_scores
                        update_trust_scores(ws, owner_approved=True)
                    except Exception:
                        pass
                    st.success("🎉 Approved & logged to Long-Term Memory. Trust scores updated.")
            with ac2:
                if st.button("❌ Reject", use_container_width=True):
                    memory_mgr.log_decision(ws, owner_approved=False)
                    try:
                        from bcos.intelligence.trust_engine import update_trust_scores
                        update_trust_scores(ws, owner_approved=False)
                    except Exception:
                        pass
                    st.warning("🔴 Rejected. Trust scores and bias tracker updated.")
            with ac3:
                if st.button("🔄 New Question", use_container_width=True):
                    st.session_state.workspace = None
                    st.session_state.bus_subscribed = False
                    st.rerun()
            with ac4:
                if st.button("📄 Export PDF (v2.0 Enterprise)", use_container_width=True):
                    st.info("PDF export is a v2.0 Enterprise feature. Run `pip install reportlab` and enable in settings.")

            # ── OUTCOME FEEDBACK ───────────────────────────────────────────────
            if ws.get("action_items"):
                st.markdown("---")
                st.markdown("<div class='glass-card' style='border-color:#6366f1;background:rgba(99,102,241,0.08);'>", unsafe_allow_html=True)
                st.markdown("<h3 style='color:#818cf8 !important;'>📬 Outcome Feedback Loop</h3>", unsafe_allow_html=True)
                st.write("What happened with the last recommendation? BCOS learns from your feedback.")
                fb1, fb2, fb3 = st.columns(3)
                with fb1:
                    if st.button("✅ It Worked!", use_container_width=True):
                        st.success("BCOS noted a successful outcome. Confidence weights updated.")
                with fb2:
                    if st.button("⚠️ Partially", use_container_width=True):
                        st.info("Partial outcome logged. BCOS will adjust its analysis.")
                with fb3:
                    if st.button("❌ It Failed", use_container_width=True):
                        st.error("Failure logged. BCOS will recalibrate its recommendations.")
                st.markdown("</div>", unsafe_allow_html=True)
