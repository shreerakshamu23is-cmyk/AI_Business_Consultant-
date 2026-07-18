# BCOS — Easy Architecture Reference
## Business Cognitive Operating System · Quick Arc Doc

> **Purpose of this doc:** One place to understand the whole system — what exists, what is being built, and how every piece connects. Written for quick reading and onboarding.

---

## 🧠 The One-Line Summary

**BCOS is an autonomous AI Business Employee.**
It is not a chatbot. It is not a dashboard. It observes your business, thinks like an MBA, runs internal debates, and speaks to you first — without waiting to be asked.

---

## 🏛️ The Big Picture (3 Layers)

```
┌─────────────────────────────────────────────────────────────────────┐
│  LAYER 3 — HUMAN INTERFACE (What the owner sees)                    │
│  Onboarding → Morning Briefing → Chat → Work Log → Approvals →     │
│  Executive Report → PDF                                              │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────────┐
│  LAYER 2 — COGNITIVE ENGINE (What BCOS is doing internally)         │
│  Observe → Goal Gap → Hypothesize → Collect Evidence → Fuse →       │
│  Debate (CFO/CMO/COO/Devil's Advocate) → Reflect → Govern → Learn   │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────────┐
│  LAYER 1 — FOUNDATION (Data, Memory, Tools, Rules)                  │
│  5 Memory Types · Tool Registry · Governance Rules · Event Bus ·    │
│  Business DNA · Lifecycle Stage · Operating Mode                    │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 🔄 The Cognitive Loop (The Heartbeat)

Every business problem runs through this cycle — continuously:

```
OBSERVE → UNDERSTAND → GOAL GAP → HYPOTHESIZE → COLLECT EVIDENCE
   ↑                                                        ↓
STORE ←── LEARN ←── GOVERN ←── REFLECT ←── DEBATE ←── FUSE EVIDENCE
```

| Step | What Happens |
|---|---|
| **OBSERVE** | New data arrives (sales, expenses, owner message) |
| **UNDERSTAND** | Context Engine loads: DNA, KPIs, open tasks, past decisions |
| **GOAL GAP** | Calculates: current margin vs target → gap drives everything |
| **HYPOTHESIZE** | Generates 5 root-cause hypotheses *before* collecting any data |
| **COLLECT** | Tool Registry selects the right tools to test each hypothesis |
| **FUSE** | Evidence Fusion merges data, removes duplicates, scores trust |
| **DEBATE** | CFO / CMO / COO / Devil's Advocate each argue their position |
| **REFLECT** | Recursive loop: Reason → Critique → Improve (until confidence ≥ 80%) |
| **GOVERN** | Hard financial + policy rules check the final strategy |
| **LEARN** | Learning Engine updates weights based on outcome |
| **STORE** | Decision Memory logs what was decided and why |
| **OBSERVE** | Loop restarts → monitors for new signals |

---

## 🧩 System Components Map

### The Brain (Gemma)
```
Gemma plays 4 roles in sequence:
  1. Context + Hypothesis Generator
  2. Committee Persona (CFO / CMO / COO / Devil's Advocate)
  3. Chief Reflection Officer (Recursive Reflection)
  4. CEO (Final synthesis + Reasoning Trace)
```

### The Body (Platform)
```
Memory Manager     → 5 memory types (see below)
Tool Registry      → Gemma discovers tools, never hardcodes them
Workspace          → Shared state object every module reads/writes
Event Bus          → All internal module communication
Governance Engine  → Hard rules that Gemma cannot override
Learning Engine    → Updates weights after every decision outcome
Opportunity Engine → Proactively scans for market signals
```

---

## 💾 The 5 Memory Types

| Memory | What It Stores | Lifetime |
|---|---|---|
| **Working** | Active cycle data (hypotheses, facts, strategies) | Cleared after each run |
| **Conversation** | Last N chat turns | Session |
| **Decision** | All past recommendations + owner approvals/rejections | Permanent |
| **Long-Term** | Business DNA, KPI history, lifecycle stage | Permanent |
| **Business** | Monthly financial health snapshots | Permanent |

---

## 🛡️ The Governance Engine (Hard Rules)

These rules are **programmatic** — Gemma cannot override them:

```
BLOCKED if:
  ✗ Strategy leads to net loss
  ✗ Spend exceeds budget cap
  ✗ Loan interest > 14%
  ✗ Plan includes employee layoffs (if policy set)
  ✗ Ethics violation (misleading marketing, child labour suppliers)

WARNING if:
  ⚠ Expense ratio > 85% of revenue

PAUSE (require human approval) if:
  ⏸ Decision amount > ₹2,00,000
```

When a rule fails → workspace is versioned (v1 → v2) and sent back to the planner to rethink.

---

## 🏗️ The Executive Operating Kernel (EOK)

The true "OS" that manages every module. Gemma is just one runtime inside the Kernel:

```
┌──────────────────────────────────────────────────────┐
│              EXECUTIVE OPERATING KERNEL              │
│                                                      │
│  Memory Manager   Tool Registry   Context Manager   │
│  Workspace Mgr    Event Bus       Governance Mgr    │
│  Learning Mgr     Gemma Runtime   Plugin Manager    │
│  🆕 Task Monitor Agent  ←  NEW                      │
└──────────────────────────────────────────────────────┘
```

---

## 🔭 The Task Monitor Agent (Custom Internal Model)

> **📄 Full Specification:** [`bcos_task_monitor_spec.md`](./bcos_task_monitor_spec.md) — Complete implementation guide: all 8 rules, full Python code, Event Bus wiring, phased upgrade path (rules → z-score stats → classifier), and decision table.

> **Key insight:** Don't build a new ML model. Build a smart monitoring agent on top of the existing Event Bus + Workspace infrastructure.

The **Task Monitor Agent** is a lightweight rule-based + statistical module inside the EOK that watches every internal event, detects unhealthy patterns, and triggers recovery automatically — without adding a new AI dependency.

### What It Watches

| Signal | Trigger | Action |
|---|---|---|
| **Cognitive loop count** | Loop runs > 5 cycles with no confidence gain | Emit `TASK_STUCK` → pause + alert owner |
| **Confidence stall** | Confidence not improving across workspace versions | Force new evidence collection pass |
| **Governance fail rate** | > 3 governance blocks in one cycle | Escalate to human approval gate |
| **Morning briefing delay** | Scheduler missed the 8am window | Re-trigger briefing + log `SCHEDULER_MISS` |
| **Gemma JSON parse failures** | Parse fails > 3× in one cycle | Switch to offline fallback mode |
| **Operating mode drift** | Mode stuck in Emergency > 30 days | Surface to owner with full context |
| **Goal stall** | Goal gap not narrowing over 4 weeks | Trigger re-evaluation of goal validity |

### How It Fits Into the Cognitive Loop

```
Event Bus  ──────────────────────────────────────────────────────────┐
   ↑  emits every internal event (workspace update, debate end, etc.) │
   │                                                                   │
[All Modules] ──→ Event Bus ──→ Task Monitor Agent                   │
                                      │                               │
                           ┌──────────┴──────────┐                   │
                           ▼                     ▼                   │
                    Rule Engine           Stats Engine                │
                 (Stuck? Failed?)      (Trend? Stall?)               │
                           │                     │                   │
                           └──────────┬──────────┘                   │
                                      ▼                               │
                            TASK_STUCK / TASK_OK /                   │
                            TASK_FAILED / TASK_RECOVERED              │
                                      │                               │
                                      ▼                               │
                         Recovery → Alert → Escalate  ───────────────┘
```

### Events It Emits (Back Into Event Bus)

| Event | Meaning |
|---|---|
| `TASK_COMPLETED` | Cycle finished successfully — log + learn |
| `TASK_STUCK` | Confidence not progressing — intervention needed |
| `TASK_FAILED` | Hard failure (Gemma down, governance infinite loop) |
| `TASK_RECOVERED` | Retry succeeded after `TASK_STUCK` |
| `SCHEDULER_MISS` | Morning briefing or KPI pulse was late |
| `LOOP_OVERRUN` | Cognitive loop exceeded max allowed cycles |

### Why Rule-Based (Not a New ML Model)

| Option | Verdict |
|---|---|
| Train a new neural model | ❌ Cold start problem, months of labelled data needed |
| Use an external APM tool | ❌ Can't see internal workspace state or business context |
| Rule-based + stats on own data | ✅ Explainable, auditable, runs on Day 1, zero new dependency |

### Phased Build Plan

| Phase | What to Build |
|---|---|
| **MVP** | Rule engine: stuck-loop detection, governance fail rate, scheduler miss |
| **Phase 3** | Statistical z-score anomaly detection on confidence history |
| **Post v2** | Small classifier trained on 6+ months of real BCOS cycle outcomes |

---

## 📦 Existing System (What Was Built Before v2.0)

### What Was Built (Old System)

| Module | What It Did |
|---|---|
| `simulator.py` | What-If math: price change, loans, employees, marketing |
| `health_score.py` | 0–100 score from margin + expense ratio rules |
| `risk_analysis.py` | Low/Medium/High based on margin thresholds |
| `benchmark.py` | Hardcoded industry margin/health benchmarks |
| `scorecard.py` | Rule-based Strength / Weakness / Priority |
| `alerts.py` | Rule-based smart alerts (margin < 15%, expenses > 80%) |
| `forecast.py` | 6-month projection from CSV trend data |
| `grade.py` | A/B/C/D rating from health + margin + risk |
| `roadmap.py` | 30/60/90-day checklist based on health/risk rules |
| `comparison.py` | Side-by-side scenario comparison (price hike vs cost cut vs loan) |
| `governance.py` | Financial hard-rule validator |
| `agent.py` | AIBusinessEmployee: plan → debate → govern → CEO synthesis |
| `app.py` | Streamlit UI with 21 sections (metrics, charts, AI report, chat) |

### What Gemma Was Doing (Old System)
- **"Generate AI Business Report" button** → single Gemma call → free-text report → PDF
- **"Ask Gemma" chat box** → owner types → Gemma answers with business context
- **agent.py** → structured flow: plan → CFO/CMO/COO debate → governance → CEO synthesis
  - **NOT wired to main app** — it existed as a separate, standalone class

### What Was Planned But NOT Built (Pre v2.0 Gap)

| Missing Feature | Why It Matters |
|---|---|
| Devil's Advocate persona | Prevents groupthink in committee |
| Tool Registry | Gemma discovers tools dynamically |
| 5 Memory Types | BCOS remembers across sessions |
| Workspace Versioning | Tracks reasoning cycles v1→v2→v3 |
| Evidence Fusion Engine | Clean, scored, deduplicated evidence |
| Dynamic Confidence Loop | Re-collects evidence if confidence < 80% |
| Goal Gap Engine | Gap drives everything, not just user questions |
| Cognitive Event Bus | Typed internal module messaging |
| Operating Modes | Emergency / Growth / Recovery adapt behaviour |
| Lifecycle Stage Engine | Startup vs Scale vs Exit changes all thresholds |
| Recursive Reflection Engine | Multi-pass Reason → Critique → Improve |
| Hypothesis Engine | Root-cause generation before any evidence |
| Memory Persistence | Owner returns days later, context restored |
| Execution Layer | Task calendar + owner notifications |
| Human Approval Gate | Pauses loop for high-stakes decisions |
| Skills Layer | Pricing / Hiring / Inventory domain skills |
| Plugin Architecture | Industry-specific KPI overrides |
| REST API Layer | For Flutter/Web frontend |
| Dynamic Trust Engine | Evidence source reliability evolves over time |

---

## 🆕 New Implementation (v2.0 — What Is Being Built Now)

### Phase-by-Phase Build Order

| Phase | What Gets Built | New Capability Unlocked |
|---|---|---|
| **Phase 0** | Project structure, tech setup | Skeleton only |
| **Phase 1a** | Cognitive Workspace + Tool Registry + Goal Gap Engine | BCOS measures the gap |
| **Phase 1b** | Hypothesis Engine + Evidence Collection + Fusion Engine | BCOS investigates problems |
| **Phase 1c** | Committee Debate (CFO/CMO/COO/DA) + Recursive Reflection | BCOS debates internally |
| **Phase 1d** | Dynamic Confidence Loop + Governance Engine | BCOS blocks bad decisions |
| **Phase 1e** | Learning Engine + All 5 Memory Types | BCOS remembers everything |
| **Phase 1f** | 🆕 Task Monitor Agent (MVP rule engine) | BCOS watches its own health |
| **Phase 2a** | Owner Onboarding (conversational, no forms) | Owner sets up BCOS Day 1 |
| **Phase 2b** | Morning Briefing (BCOS speaks first at 8am) | BCOS is proactive |
| **Phase 2c** | Chat Interface (BCOS initiates conversation) | Conversation-first UX |
| **Phase 2d** | Human Approval Gate (pauses for big decisions) | Owner controls risk |
| **Phase 2e** | Live Work Log (real-time thinking visible) | Owner sees BCOS reasoning |
| **Phase 2f** | Weekly Executive Report + PDF | Auto-generated weekly summary |
| **Phase 3** | Dynamic Trust Engine + Lifecycle Engine + Skills Layer + 🆕 Task Monitor Stats Layer | BCOS gets smarter over time |
| **Phase 4** | Industry Plugins + REST API | Multi-industry + mobile support |
| **Phase 5a** | Cash Runway Engine + Goal Validity Engine | Catches impossible goals + cash crises |
| **Phase 5b** | Outcome Feedback Loop | Learns from real-world outcomes |
| **Phase 5c** | Stress Testing Module | Every plan tested under 3 failure scenarios |
| **Phase 5d** | Crisis Early Warning System | Detects trajectory before emergency hits |
| **Phase 5e** | Break-Even Engine + Working Capital Engine | Full financial picture beyond P&L |
| **Phase 5f** | Tax & Regulatory Calendar | GST / advance tax deadlines in morning briefing |
| **Phase 5g** | Competitor Intelligence Module | CMO persona gets real competitor signals |
| **Phase 5h** | Peer Cohort Benchmarking | Benchmarks calibrated to real peer group |
| **Phase 5i** | Owner Bias Detection | Watches owner's decision patterns |
| **Phase 5j** | Seasonal Learning Engine | Business-specific seasonality (not generic calendars) |
| **Phase 5k** | Customer Churn Signal Engine | Revenue-proxy churn detection without CRM |
| **Phase 5l** | Multi-Owner Role Access | Partners, accountants, managers get role access |

---

## 📁 New Project File Structure

```
bcos/
  core/
    workspace.py          ← Cognitive Workspace (shared state)
    event_bus.py          ← Internal typed event system
    state_machine.py      ← IDLE / MONITORING / DEBATING / LEARNING
    monitor.py            ← 🆕 Task Monitor Agent (rule engine + stats)
    memory/
      working.py          ← Active cycle memory
      conversation.py     ← Last N chat turns
      decision.py         ← All past decisions + outcomes
      long_term.py        ← Business DNA, KPI history
      session.py          ← Persist across owner sessions
  tools/
    registry.py           ← Tool Registry
    simulator.py          ← What-If math
    health_score.py       ← Health score calculator
    risk_analysis.py      ← Risk level engine
    benchmark.py          ← Industry benchmarks
    forecast.py           ← 6-month forecast
    scorecard.py          ← Strength / Weakness / Priority
    alerts.py             ← Rule-based alerts
  intelligence/
    hypothesis.py         ← Hypothesis Engine
    fusion.py             ← Evidence Fusion Engine
    committee.py          ← CFO / CMO / COO / Devil's Advocate
    reflection.py         ← Recursive Reflection Engine
    confidence.py         ← Dynamic Confidence Loop
    governance.py         ← Financial + Policy constraints
    learning.py           ← Update weights after each cycle
    opportunity.py        ← Proactive opportunity scanner
  lifecycle/
    dna.py                ← Business DNA profiles
    stage.py              ← Lifecycle stage engine
    mode.py               ← Operating Mode
  interface/
    onboarding.py         ← Day 1 owner setup
    briefing.py           ← Daily morning briefing
    chat.py               ← Chat interface
    approval.py           ← Human approval gate
    report.py             ← Executive report builder
    pdf.py                ← PDF export
  gemma/
    client.py             ← Gemma/Ollama connection
    prompts.py            ← All prompt templates
  app.py                  ← Main entry (Streamlit)
```

---

## 🎭 The 4 Gemma Prompt Roles

| Role | Input | Output |
|---|---|---|
| **1. Hypothesis Generator** | context_pack, goal_gap, operating_mode | JSON list of 5 root-cause hypotheses |
| **2. Committee Persona** (×4) | fused_evidence, hypothesis, DNA_profile | Structured opinion: position / reasoning / risk / alternative |
| **3. Chief Reflection Officer** | draft_strategy, committee_opinions | Revised strategy JSON (loops until confidence ≥ 80%) |
| **4. CEO (Final Synthesis)** | all debate opinions, governance results, reflection history | Reasoning Trace JSON (question · goal · gap · hypotheses · evidence · conflicts · governance · confidence · final_decision) |

---

## 🧭 Business Lifecycle Stages

```
Idea → Validation → Launch → Operations → Growth → Scale → Transformation → Exit
```

Each stage changes: system prompts to Gemma, KPI thresholds, committee debate focus, calendar task priorities.

---

## ⚙️ Business Operating Modes

| Mode | Triggered When | What Changes |
|---|---|---|
| **Normal** | Standard operations | Standard advisory cycle |
| **Growth** | Revenue scaling phase | Aggressive expansion metrics allowed |
| **Emergency** | Margin below critical threshold | Conservative, risk-minimizing only |
| **Recovery** | Post-crisis state | Cash preservation priority, no expansion |
| **Innovation** | R&D / pivot phase | High-risk ideas tolerated |
| **Expansion** | Geographic / product spread | Focus on spread, logistics, market share |

---

## 🏷️ Business DNA Profiles

DNA sets the advisory "personality" — how conservative or aggressive all recommendations are:

| DNA | Risk Tolerance | Primary Focus |
|---|---|---|
| **Startup** | Medium | Growth, speed, iteration |
| **Toyota** | Low | Efficiency, lean ops, cost control |
| **STHAVISHTAH** | Very Low | Loyalty, retention, stability |

---

## 📊 Tech Stack

| Layer | MVP | v2 |
|---|---|---|
| UI | Streamlit + Glassmorphism CSS | FastAPI + React |
| AI Brain | Gemma via Ollama (local) | Gemini API (cloud) |
| Database | SQLite | PostgreSQL |
| PDF Export | ReportLab | ReportLab |
| Charts | Plotly | Plotly |
| Scheduler | Python `schedule` + threading | Celery / background tasks |

---

## 🔗 End-to-End Data Flow (One Full Cognitive Cycle)

```
Owner / Scheduler triggers new cycle
         │
         ▼  (Task Monitor: emits CYCLE_START event)
[1]  Context Engine
     Loads: DNA · KPIs · goals · open tasks · past decisions · market signals
         │
[2]  Goal Gap Engine
     Current Margin 18% → Target 25% → Gap = -7%  ← drives everything below
         │
[3]  Hypothesis Engine  (Gemma Role 1)
     Generates 5 root-cause hypotheses
         │
[4]  Tool Registry → selects tools → Evidence Collection
     financial_kpi · what_if_simulator · forecast · benchmark · opportunity
         │
[5]  Evidence Fusion Engine
     Deduplicates · detects contradictions · scores by Dynamic Trust Score
         │
[6]  Committee Debate  (Gemma Role 2 × 4)
     CFO  → capital risk
     CMO  → demand + pricing
     COO  → ops + logistics
     DA   → "Why will this fail?"
         │
[7]  Recursive Reflection Engine  (Gemma Role 3)
     Reason → Critique → Improve → loop until confidence ≥ 80%
         │
         ▼  (Task Monitor: checks loop count + confidence trend)
[8]  Dynamic Confidence Loop
     < 80%? → Back to evidence collection
     ≥ 80%? → Pass to Governance
     > 5 cycles with no gain? → Task Monitor emits TASK_STUCK → escalate
         │
[9]  Governance Engine  (Pure code — no Gemma)
     FAIL? → Version workspace v2 → return to planner
     > 3 fails? → Task Monitor emits GOVERNANCE_OVERLOAD → alert owner
     PASS? → Continue
         │
[10] CEO Synthesis  (Gemma Role 4)
     Outputs full Reasoning Trace JSON
         │
[11] Learning Engine
     Logs decision · evidence · confidence · owner response
         │
[12] Memory Update
     Decision Memory + Long-Term Memory updated
         │
         ▼  (Task Monitor: emits TASK_COMPLETED or TASK_FAILED)
[13] Human Interface Layer
     Morning Briefing · Chat · Approval Gate · Live Work Log · Report
     (Scheduler miss? → Task Monitor emits SCHEDULER_MISS → re-trigger)
         │
[14] Owner responds  (Approve / Reject / Ask more)
         │
[15] Cognitive Loop restarts → OBSERVE again
```

---

## ✅ What "Done" Looks Like (Owner's Day)

```
8:00 AM  BCOS sends Morning Briefing automatically
         "Your margin held at 18.2%. Gap: -6.8%.
          I'm investigating 3 possible causes.
          One decision needs your approval today."

9:14 AM  Owner opens chat — BCOS speaks first:
         "I noticed margin dipped below 18% for the first time in 3 months.
          Want me to investigate why?"
         Owner: "Yes."
         BCOS: [thinking... 30 seconds — live work log visible]
         BCOS: "Root cause: Supplier A raised prices 6%.
                CFO: Renegotiate immediately.
                COO: Add Supplier B as backup.
                My recommendation: Negotiate first. Confidence: 89%."

9:15 AM  BCOS: "Shall I prepare a negotiation brief?"
         Owner: "Yes."
         BCOS: "Done. Added to your Executive Calendar for Friday follow-up."

Friday   Weekly Executive Report auto-generated:
         Decisions made · Opportunities detected · Next week priorities · PDF ready.
```

---

## 📂 Linked Documents

| Document | Purpose |
|---|---|
| [`bcos_version_roadmap.md`](./bcos_version_roadmap.md) | 🆕 Complete version plan: MVP → v1.0 → v1.5 → v2.0 → v3.0 |
| [`bcos_architecture_overview.md`](./bcos_architecture_overview.md) | Full architecture — all 30 intelligence layers + code blueprints |
| [`bcos_task_monitor_spec.md`](./bcos_task_monitor_spec.md) | Task Monitor Agent — full spec, code, and integration guide |
| [`bcos_implementation_plan.md`](./bcos_implementation_plan.md) | Phase-by-phase step-by-step build instructions |
| [`existing_system_draft.md`](./existing_system_draft.md) | Pre-v2.0 legacy system documentation |

---

*Last updated: July 2026 · Version 2.0*
*Sources: bcos_architecture_overview.md · bcos_implementation_plan.md · existing_system_draft.md*
*Added: Task Monitor Agent (July 2026) · Version Roadmap (July 2026)*
