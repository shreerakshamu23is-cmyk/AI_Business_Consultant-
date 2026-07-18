# BCOS Implementation Plan
## Business Cognitive Operating System — Full Build Plan (v1.0)

> Architecture source: `bcos_architecture_overview.md`
> This plan covers both the backend cognitive engine AND how the owner experiences the system, step by step.

---

## What We Are Building

BCOS is **not a dashboard. Not a chatbot. Not a tool.**
It is an autonomous AI business employee that:
- Observes the business on its own
- Thinks proactively like an MBA
- Speaks to the owner first — does not wait to be asked
- Runs a full internal debate before giving any recommendation
- Learns from every decision the owner makes

---

## The Two Layers We Are Building

```
┌──────────────────────────────────────────────────────────────────────┐
│  LAYER 1: HOW THE OWNER EXPERIENCES IT (Human Interface)             │
│  Onboarding → Daily Briefing → Chat → Alerts → Approvals → Reports  │
└────────────────────────────┬─────────────────────────────────────────┘
                             │
┌────────────────────────────▼─────────────────────────────────────────┐
│  LAYER 2: WHAT BCOS IS DOING INTERNALLY (Cognitive Engine)           │
│  Observe → Hypothesize → Collect → Debate → Govern → Learn → Store   │
└──────────────────────────────────────────────────────────────────────┘
```

---

## Phase 0 — Foundation Setup

**Goal:** Get the project skeleton running. No AI yet.

### Step 0.1 — Project Structure
```
bcos/
  core/
    workspace.py          ← Cognitive Workspace (shared state object)
    event_bus.py          ← Internal typed event system
    state_machine.py      ← BCOS states: IDLE / MONITORING / DEBATING...
    memory/
      working.py          ← Active cycle memory (cleared after each run)
      conversation.py     ← Last N chat turns
      decision.py         ← All past decisions + outcomes
      long_term.py        ← Business profile, DNA, KPI history
      session.py          ← Persist across owner sessions
  tools/
    registry.py           ← Tool Registry (Gemma discovers tools here)
    simulator.py          ← What-If math engine
    health_score.py       ← Health score calculator
    risk_analysis.py      ← Risk level engine
    benchmark.py          ← Industry benchmarks
    forecast.py           ← 6-month forecast engine
    scorecard.py          ← Strength / Weakness / Priority
    alerts.py             ← Rule-based financial alerts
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
    mode.py               ← Operating Mode (Normal/Emergency/Growth...)
  interface/
    onboarding.py         ← Day 1 owner setup flow
    briefing.py           ← Daily morning briefing generator
    chat.py               ← Chat interface (BCOS speaks first)
    approval.py           ← Human approval gate
    report.py             ← Executive report builder
    pdf.py                ← PDF export
  gemma/
    client.py             ← Gemma/Ollama connection
    prompts.py            ← All prompt templates
  app.py                  ← Main entry point (Streamlit)
  data/
    sample_data.csv
```

### Step 0.2 — Tech Stack
```
Backend:       Python 3.11+
UI Framework:  Streamlit (MVP) → FastAPI + React (v2)
AI Brain:      Gemma via Ollama (local) or Gemini API (cloud)
Database:      SQLite (MVP) → PostgreSQL (v2)
PDF:           ReportLab
Charts:        Plotly
Scheduler:     Python schedule + threading
```

---

## Phase 1 — The Cognitive Core (Backend Brain)

**Goal:** BCOS can think through a business problem start to finish.
No UI yet. Runs in terminal.

---

### Step 1.1 — Cognitive Workspace

The central shared object every module reads and writes to.

```python
workspace = {
  "mission":              "Maximize success, minimize risk",
  "current_goal":         "Increase margin to 25%",
  "goal_gap":             -7.0,
  "business_context":     {},
  "operating_mode":       "Normal",    # Normal / Growth / Emergency / Recovery
  "lifecycle_stage":      "Operations",
  "dna_profile":          "Startup",
  "hypotheses":           [],
  "facts":                [],
  "unknown_facts":        [],
  "possible_strategies":  [],
  "rejected_strategies":  [],
  "confidence":           0,
  "version":              1            # increments each reflection cycle
}
```

**What it enables:**
Every module (CFO, CMO, Governance, Learning) reads from and writes
to this single workspace. Nothing is siloed.

---

### Step 1.2 — Tool Registry

Gemma does not hardcode which tools to use. It queries the registry first.

```python
TOOL_REGISTRY = {
  "financial_kpi":     { inputs: [revenue, expenses], outputs: [profit, margin, health] },
  "what_if_simulator": { inputs: [revenue, expenses, changes...], outputs: [projected_profit] },
  "forecast_engine":   { inputs: [monthly_history], outputs: [6_month_forecast] },
  "benchmark_engine":  { inputs: [industry, margin], outputs: [benchmark_report] },
  "opportunity_engine":{ inputs: [industry, region, date], outputs: [opportunity_list] }
}
```

**Owner experience:** None directly. This runs invisibly inside BCOS.

---

### Step 1.3 — Goal Gap Engine

Before anything else, BCOS calculates the gap.

```
Current Margin:  18%
Target Margin:   25%
Gap:             -7%  ← This drives everything that follows
```

BCOS uses this gap to decide:
- What hypotheses to generate
- What evidence to collect
- What the committee should debate
- What mode to operate in

**Owner experience:** Owner sees this gap on the dashboard as:
> "You are 7% below your profit target. Here is what BCOS is working on."

---

### Step 1.4 — Hypothesis Engine

Before collecting any evidence, BCOS generates root causes.

```
Business context: Sales fell 15% this month.

BCOS generates:
  1. Inventory stockout (probability: High)
  2. Pricing mismatch vs. competitors (probability: Medium)
  3. Marketing spend dropped (probability: Medium)
  4. Competitor launched a discount (probability: Low)
  5. Seasonality / demand dip (probability: Low)
```

Each hypothesis drives targeted evidence collection.
BCOS does not collect random data — it collects data to test specific hypotheses.

**Owner experience:** Owner sees this as:
> "I'm investigating 5 possible causes for the margin drop.
>  Leading hypothesis: Inventory stockout."

---

### Step 1.5 — Evidence Collection (via Tool Registry)

BCOS selects which tools to run based on the hypotheses.

```
Hypothesis: Inventory stockout
→ Runs: financial_kpi, what_if_simulator, benchmark_engine

Hypothesis: Marketing spend dropped
→ Runs: scorecard, benchmark_engine, opportunity_engine
```

All evidence flows back into the Workspace.

---

### Step 1.6 — Evidence Fusion Engine

Merges all evidence into one clean, scored graph.

```
Actions:
  - Remove duplicate data points from multiple tool outputs
  - Detect contradictions ("CFO data says margin 18%, scorecard says 21%")
  - Score each data point by Dynamic Trust Score
    (accuracy_history × freshness × conflict_rate)
  - Build a single unified evidence object for the committee
```

**Owner experience:** None directly. Ensures the committee gets clean facts.

---

### Step 1.7 — Committee Debate

Four personas debate the fused evidence.

```
CFO  → "The loan interest will cost ₹5k/month. Cash runway is 3 months. Too risky."
CMO  → "Demand is strong. If we don't stock up, we lose the season."
COO  → "Storage is 85% full. We need to clear current stock first."
DA   → "Even if approved — what stops churn continuing after we buy stock?"
```

Each opinion is structured:
- Position (approve / reject / conditional)
- Reasoning
- Risk flagged
- Alternative suggested

Conflicts between personas are recorded in the workspace.

---

### Step 1.8 — Recursive Reflection Engine

BCOS does not accept the first draft strategy. It critiques it.

```
Cycle 1:
  Draft: "Take full ₹5L loan."
  Critique: "DA flagged unresolved churn. Cash risk unacceptable."
  Improvement: "Reduce to ₹2L loan, only for marketing. Fix churn first."

Cycle 2:
  Draft: "₹2L loan for marketing."
  Critique: "COO: storage still at 85%. Marketing spend before clearing stock is wasteful."
  Improvement: "No loan. Clear stock via flash sale. Then reassess."

Confidence rises: 58% → 74% → 89%
→ Passes to Governance.
```

---

### Step 1.9 — Dynamic Confidence Loop

```
If confidence < 80%:
  → Collect more evidence
  → Run another reflection cycle
  → Re-score confidence

If confidence >= 80%:
  → Pass to Governance Engine
```

---

### Step 1.10 — Governance Engine

Hard rules that cannot be overridden by Gemma.

```
Financial Rules:
  - strategy leads to net loss          → BLOCKED (send back to planner)
  - spend > budget cap                  → BLOCKED
  - expense ratio > 85%                 → WARNING

Policy Rules:
  - no employee layoffs                 → BLOCKED if plan includes layoffs
  - loan interest > 14%                 → BLOCKED
  - decision amount > ₹2,00,000         → PAUSE → require human approval
  - ethics violations (misleading ads)  → BLOCKED
```

If a rule fails → the workspace is versioned (v2) and sent back to the planner.
The planner revises the strategy and runs the cycle again.

---

### Step 1.11 — Learning Engine

After every approved decision, BCOS records:
- What was decided
- What evidence was used
- What confidence score it had
- What the owner approved or rejected

Next time a similar question comes in, this history informs the reasoning.

---

## Phase 2 — The Human Interface Layer

**Goal:** BCOS speaks to the owner. The owner experiences it as a business employee, not a tool.

---

### Step 2.1 — Day 1: Owner Onboarding

The owner does not get dropped into a dashboard.
BCOS has a conversation to understand the business first.

```
BCOS:  "Hello. I'm BCOS — your AI business advisor.
        Before I can help you, I need to understand your business.
        Let's do this quickly. What is your business name and what do you sell?"

Owner: "ABC Traders. We sell electronics retail."

BCOS:  "Got it. What is your primary goal right now?
        For example: increase profit, reduce costs, prepare to expand, survive a slow period."

Owner: "I want to increase my profit margin."

BCOS:  "What margin are you at today, and what is your target?"

Owner: "Around 18%. I want to get to 25%."

BCOS:  "Great. How would you describe your approach to risk?
        Conservative (protect what you have), Balanced, or Growth-focused (take risks for higher return)?"

Owner: "Balanced."

BCOS:  "Last question for now — do you have monthly revenue and expense data?
        You can upload a CSV or enter last month's numbers manually."
```

After onboarding:
- Business DNA profile is set
- Goals and target margin are stored
- Lifecycle stage is determined
- Operating Mode is set to Normal
- BCOS runs its first full cognitive loop silently
- Owner gets their first Morning Briefing

**What the owner sees:**
A clean conversational onboarding screen. Simple questions. No forms. No dashboards yet.

---

### Step 2.2 — The Daily Morning Briefing

Every morning, BCOS speaks first. The owner does not have to ask anything.

```
BCOS Morning Briefing — 8:00 AM

Good morning, Ajith.

Here is what happened since yesterday:

  FINANCIAL HEALTH
  Your margin held at 18.2%. Target: 25%. Gap: -6.8%.
  Expense ratio crept up to 79% (was 76% last week). Watch this closely.

  WHAT I AM WORKING ON
  I am investigating 3 possible causes for the rising expense ratio:
    1. Supplier cost increase (most likely)
    2. Staff overtime spike
    3. Untracked logistics expenses

  OPPORTUNITY DETECTED
  Diwali is in 5 weeks. Retail demand typically rises 30–40%.
  Your current stock covers 18 days. I recommend reviewing inventory this week.

  ACTION NEEDED FROM YOU
  One decision requires your approval:
    → I recommend renegotiating with Supplier A to reduce cost by 8%.
      Confidence: 86%. Estimated margin improvement: +1.4%.
      [Approve] [Reject] [Ask me more]

  TODAY'S FOCUS
  Priority 1: Supplier negotiation approval
  Priority 2: Review inventory levels for Diwali
  Priority 3: Clear slow-moving stock (COO flagged this)
```

**What the owner sees:**
A clean card-based interface. BCOS talking to them, not waiting for them.
Three big buttons: Approve / Reject / Ask me more.

---

### Step 2.3 — The Chat Interface (BCOS Speaks First)

The chat is not a search box. BCOS is always present in the conversation.

```
BCOS:  "I noticed your margin dipped below 18% for the first time in 3 months.
        Do you want me to investigate why?"

Owner: "Yes."

BCOS:  "I'll run a full analysis. This will take about 30 seconds.
        [BCOS is thinking... Hypothesis Engine running... CFO debating...]"

BCOS:  "Done. Here is what I found:

        Root Cause (87% confidence): Supplier A increased prices by 6% last month.
        This added ₹18,000/month to your expenses.

        The CFO recommends renegotiating immediately.
        The COO says switch to Supplier B as a backup option.
        The Devil's Advocate warned: switching suppliers mid-season carries delivery risk.

        My recommendation: Negotiate with Supplier A first (2 weeks).
        If no agreement, move 20% of orders to Supplier B.
        Confidence: 89%.

        Do you want me to prepare a negotiation brief?"

Owner: "Yes, prepare it."

BCOS:  "Done. The negotiation brief is ready.
        I've also added a reminder to your Executive Calendar for next Friday
        to review the outcome."
```

**What the owner sees:**
WhatsApp-style chat. BCOS messages appear first. Owner just responds.
No menus. No buttons to navigate. It feels like texting an employee.

---

### Step 2.4 — The Human Approval Gate

For high-stakes decisions, BCOS pauses and waits.

```
BCOS:  "I have completed my analysis of the ₹3 lakh inventory purchase.

        Decision Summary:
          Recommended action:  Buy ₹3L of stock for Diwali season
          Expected return:     ₹52,000 additional profit
          Risk:                Medium (cash runway drops to 6 weeks)
          Governance:          PASS (within budget cap)
          Confidence:          84%

        This decision requires your approval because it exceeds ₹2,00,000.

        [Approve — Execute this plan]
        [Reject — Suggest alternatives]
        [Ask more questions first]"

Owner: [Approve]

BCOS:  "Decision approved and logged. I've recorded this in your Decision Memory.
        I'll check in with you in 2 weeks on the outcome."
```

---

### Step 2.5 — The Live Work Log

The owner can see BCOS thinking in real time.

```
BCOS Work Log — Live View

09:14:02  [OBSERVE]       Sales data updated. Margin: 18.2%
09:14:03  [GOAL GAP]      Gap detected: -6.8% below target
09:14:04  [HYPOTHESIZE]   Generated 4 root cause hypotheses
09:14:05  [COLLECT]       Running: financial_kpi, benchmark_engine
09:14:07  [FUSE]          Evidence merged. 2 contradictions resolved.
09:14:08  [DEBATE]        CFO: flagging cash flow concern
09:14:09  [DEBATE]        CMO: demand signal strong for Q4
09:14:10  [DEBATE]        COO: logistics bottleneck risk
09:14:11  [DEBATE]        Devil's Advocate: what if demand doesn't materialise?
09:14:13  [REFLECT]       Confidence 68%. Running reflection cycle 2.
09:14:15  [REFLECT]       Confidence 89%. Passing to Governance.
09:14:16  [GOVERN]        All checks passed.
09:14:17  [DELIVER]       Recommendation ready. Awaiting owner approval.
```

**What the owner sees:**
A live scrolling log — like watching an employee work at their desk.
This builds trust. The owner sees exactly why a recommendation was made.

---

### Step 2.6 — The Executive Report

At the end of each week, BCOS generates a full report automatically.

```
ABC Traders — Weekly Executive Report
Week of: 14–18 July 2026

SUMMARY
  Revenue this week:    ₹4,12,000
  Expenses:             ₹3,38,000
  Profit:               ₹74,000
  Margin:               17.9% (target: 25%, gap: -7.1%)
  Health Score:         71/100
  Risk Level:           Medium

DECISIONS MADE THIS WEEK
  1. Supplier renegotiation initiated (confidence: 89%)
     Status: Pending outcome
  2. Diwali inventory order approved (₹3L)
     Status: Order placed

OPPORTUNITIES DETECTED
  - Diwali demand window: 5 weeks
  - Government MSME subsidy announced (check eligibility)

WHAT BCOS IS MONITORING
  - Expense ratio trend (currently 79%, threshold: 85%)
  - Supplier A renegotiation outcome

NEXT WEEK PRIORITIES
  1. Follow up on supplier negotiation
  2. Confirm Diwali inventory delivery
  3. Apply for MSME subsidy (deadline: Aug 15)
```

---

## Phase 3 — Intelligence Upgrades

**Goal:** Make BCOS smarter over time.

### Step 3.1 — Dynamic Trust Engine
Evidence sources are scored and updated after every cycle.
A source that was wrong last time gets a lower trust score next time.

### Step 3.2 — Business Lifecycle Engine
BCOS automatically detects lifecycle stage changes.
Example: when revenue doubles and margin stabilises → promotes from Launch to Operations stage.
All prompts, KPI thresholds, and committee focus areas update automatically.

### Step 3.3 — Skills Layer
Before reasoning, BCOS selects the right domain skill.
```
Owner asks about pricing → selects: pricing_strategy skill
Owner asks about hiring  → selects: hiring_planning skill
Owner asks about loan    → selects: financial_planning + risk_management skills
```

### Step 3.4 — External Knowledge Router
Connects to real-world data:
- Government API (subsidies, policies)
- Market API (commodity prices)
- News API (competitor events)
- Weather API (demand seasonality)

---

## Phase 4 — Plugin Architecture & API Layer

**Goal:** Support different industries and external frontends.

### Step 4.1 — Industry Plugins
```
RetailPlugin:       target_margin=22%, focus on inventory turns + footfall
HealthcarePlugin:   compliance mode on, patient safety checks
ManufacturingPlugin:OEE focus, downtime thresholds, waste tracking
RestaurantPlugin:   food cost ratio, table turnover, peak hour analysis
```

### Step 4.2 — REST API
```
POST /onboard                → Create business profile
POST /advisory               → Run full cognitive cycle
POST /chat                   → Chat message (BCOS responds)
GET  /briefing               → Get today's morning briefing
GET  /report/{session_id}    → Get weekly executive report
POST /approve/{decision_id}  → Owner approves/rejects a decision
GET  /reasoning-trace/{id}   → Full audit log of a recommendation
GET  /goals                  → Current goals + gap
```

---

## Build Order (MVP First)

| Phase | What Gets Built | Owner Experience Unlocked |
|---|---|---|
| Phase 0 | Project structure, tech setup | Nothing yet |
| Phase 1a | Workspace + Tool Registry + Goal Gap | BCOS can measure the gap |
| Phase 1b | Hypothesis + Evidence + Fusion | BCOS can investigate problems |
| Phase 1c | Committee Debate + Reflection | BCOS debates internally |
| Phase 1d | Confidence Loop + Governance | BCOS blocks bad decisions |
| Phase 1e | Learning Engine + Memory | BCOS remembers past decisions |
| Phase 2a | Onboarding flow | Owner sets up BCOS on Day 1 |
| Phase 2b | Morning Briefing | BCOS speaks to owner every morning |
| Phase 2c | Chat interface | Owner can ask anything, BCOS responds |
| Phase 2d | Human Approval Gate | Owner approves big decisions |
| Phase 2e | Live Work Log | Owner sees BCOS thinking in real time |
| Phase 2f | Executive Report + PDF | Weekly report auto-generated |
| Phase 3 | Trust Engine + Lifecycle + Skills | BCOS gets smarter |
| Phase 4 | Plugins + REST API | Multi-industry + mobile support |
| Phase 5a | Cash Runway Engine + Goal Validity Engine | BCOS catches impossible goals and cash crises |
| Phase 5b | Outcome Feedback Loop | BCOS learns from real outcomes, not just approvals |
| Phase 5c | Stress Testing Module | Every recommendation tested under 3 failure scenarios |
| Phase 5d | Crisis Early Warning System | BCOS detects the trajectory before the emergency hits |
| Phase 5e | Break-Even Engine + Working Capital Engine | Complete financial picture beyond P&L |
| Phase 5f | Tax & Regulatory Calendar | GST / advance tax deadlines in morning briefing |
| Phase 5g | Competitor Intelligence Module | CMO persona gets real competitor signals |
| Phase 5h | Peer Cohort Benchmarking | Benchmarks calibrated to real business peer group |
| Phase 5i | Owner Bias Detection | BCOS watches the owner's decision patterns |
| Phase 5j | Seasonal Learning Engine | Business-specific seasonality, not generic calendars |
| Phase 5k | Customer Churn Signal Engine | Revenue-proxy churn detection without a CRM |
| Phase 5l | Multi-Owner Role Access | Partners, accountants, managers get role-appropriate access |

---

## Verification Plan

After each phase, verify:
- Phase 1: Run `agent.execute_advisory_cycle()` in terminal → does it output a structured JSON reasoning trace?
- Phase 2: Launch Streamlit → does the morning briefing appear without the owner asking anything?
- Phase 2c: Type in chat → does BCOS respond with evidence-backed answers?
- Phase 2d: Trigger a ₹2L+ decision → does it pause and show the approval gate?
- Phase 3: Ask same question twice → does the second answer improve based on memory?
- Phase 5a: Set an unrealistic target (40% margin, retail) → does Goal Validity Engine flag it?
- Phase 5a: Enter low cash balance → does Cash Runway Engine switch mode to Emergency?
- Phase 5b: Approve a decision → does BCOS ask for outcome 2 weeks later?
- Phase 5c: Propose a strategy → does Stress Testing run 3 auto-scenarios in the Reasoning Trace?
- Phase 5d: Enter 3 weeks of declining margin → does Yellow Alert fire in Morning Briefing?
- Phase 5e: Enter expense data with fixed/variable split → does Break-Even date appear?
- Phase 5f: Test on 19th of any month → does GST filing reminder appear in briefing?
- Phase 5i: Reject cost-reduction 4 times in a row → does Blind Spot Alert appear in briefing?
- Phase 5j: Load 12 months of revenue history → does seasonal index override the generic festival calendar?
- Phase 5k: Simulate declining revenue per transaction → does Churn Signal score rise above 60?

---

> Next Step: Approve this plan → Begin Phase 0 project setup.
