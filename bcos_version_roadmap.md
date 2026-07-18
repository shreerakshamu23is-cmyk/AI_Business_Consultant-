# BCOS Version Roadmap
## Business Cognitive Operating System · From MVP to Platform

> **Document Type:** Version & Release Plan
> **Version:** 1.0 · July 2026
> **Cross-references:** `bcos_architecture_overview.md` · `bcos_easy_arc.md` · `bcos_implementation_plan.md` · `bcos_task_monitor_spec.md`

---

## 🗺️ The Big Picture

```
MVP ──────► v1.0 ──────► v1.5 ──────► v2.0 ──────► v3.0
  │              │              │              │              │
Proof       Full Cognitive  Financial     Enterprise     Platform
of Concept  Loop + UI       Intelligence  Grade OS       + SaaS
  │              │              │              │              │
Terminal    Streamlit       Streamlit+    FastAPI+       Multi-tenant
only        (local)         (cloud-ready) React          + Mobile
```

---

## 📋 Version Summary Table

| Version | Codename | Goal | UI | AI | DB | Status |
|---|---|---|---|---|---|---|
| **MVP** | `Skeleton` | Backend cognitive loop working in terminal | None | Gemma/Ollama | In-memory | 🔧 Build |
| **v1.0** | `Hackathon Demo` | Full loop + Streamlit UI + owner experience | Streamlit | Gemma/Ollama | SQLite | 🔧 Build |
| **v1.5** | `Startup Alpha` | Financial intelligence + real-world safety layers | Streamlit | Gemma/Ollama | SQLite | 📋 Planned |
| **v2.0** | `Enterprise` | Full EOK kernel + advanced intelligence | FastAPI + React | Gemini API | PostgreSQL | 📋 Planned |
| **v3.0** | `Platform` | Multi-tenant SaaS + mobile + marketplace | FastAPI + React | Gemini API | PostgreSQL | 🔮 Future |

---

---

# 🏗️ MVP — `Skeleton`
## Cognitive Loop Working End-to-End in Terminal

> **Goal:** Prove the cognitive loop works. No UI. Runs in terminal.
> **Phases Covered:** Phase 0 + Phase 1 (1a → 1f)
> **Timeline Estimate:** Weeks 1–3

---

### What Gets Built

| Phase | Module | What It Does |
|---|---|---|
| **Phase 0** | Project structure | Folders, tech stack, empty files |
| **Phase 1a** | Cognitive Workspace | Shared state object every module reads/writes |
| **Phase 1a** | Tool Registry | Gemma discovers tools — never hardcodes them |
| **Phase 1a** | Goal Gap Engine | Measures gap between current and target margin |
| **Phase 1b** | Hypothesis Engine | Generates 5 root-cause hypotheses before collecting evidence |
| **Phase 1b** | Evidence Collection | Tool Registry selects right tools per hypothesis |
| **Phase 1b** | Evidence Fusion Engine | Deduplicates, scores, resolves contradictions |
| **Phase 1c** | Committee Debate | CFO / CMO / COO / Devil's Advocate each argue their view |
| **Phase 1c** | Recursive Reflection | Reason → Critique → Improve until confidence ≥ 80% |
| **Phase 1d** | Dynamic Confidence Loop | Re-collects evidence if confidence < 80% |
| **Phase 1d** | Governance Engine | Hard rules: blocks bad decisions programmatically |
| **Phase 1e** | Learning Engine | Records decisions + outcomes for future reasoning |
| **Phase 1e** | All 5 Memory Types | Working / Conversation / Decision / Long-term / Business |
| **Phase 1f** | Task Monitor Agent | Watches loop health: stuck loops, governance fails, scheduler misses |

### What the MVP Can Do
```
Terminal input:
  → Business metrics (revenue, expenses, goals)
  → Owner question

Terminal output:
  → Reasoning Trace JSON
  → Final decision with confidence score
  → Governance check results
  → Committee debate opinions
```

### Tech Stack — MVP
```
Language:   Python 3.11+
AI Brain:   Gemma via Ollama (runs 100% locally)
Database:   In-memory dict / JSON files
UI:         None (terminal only)
Scheduler:  None yet
```

### MVP Success Criteria
- [ ] `agent.execute_advisory_cycle()` runs without error
- [ ] Outputs a valid Reasoning Trace JSON
- [ ] Confidence score reaches ≥ 80% before passing to governance
- [ ] Governance blocks a net-loss strategy
- [ ] Task Monitor detects a stuck loop and emits `TASK_STUCK`
- [ ] Decision is logged to Decision Memory

---

---

# 🚀 v1.0 — `Hackathon Demo`
## Full Cognitive Loop + Streamlit UI + Owner Experience

> **Goal:** Owner can use BCOS. BCOS speaks first. Everything runs locally.
> **Phases Covered:** Phase 2 (2a → 2f)
> **Timeline Estimate:** Weeks 4–7
> **Built on top of:** MVP

---

### What Gets Added

| Phase | Feature | Owner Experience |
|---|---|---|
| **Phase 2a** | Owner Onboarding | Conversational setup — no forms. BCOS asks questions. |
| **Phase 2b** | Morning Briefing | Every day at 8am, BCOS sends a briefing without being asked |
| **Phase 2c** | Chat Interface | BCOS speaks first. Owner just responds. |
| **Phase 2d** | Human Approval Gate | Big decisions (>₹2L) pause and wait for owner |
| **Phase 2e** | Live Work Log | Owner watches BCOS think in real time |
| **Phase 2f** | Executive Report + PDF | Auto-generated weekly summary |

### What the Owner Sees — v1.0
```
Day 1 — Onboarding:
  BCOS: "What is your business name and what do you sell?"
  BCOS: "What is your current margin, and what's your target?"
  BCOS: "How would you describe your risk tolerance?"

Every Morning — Briefing:
  "Your margin held at 18.2%. Gap: -6.8%.
   I'm investigating 3 causes. One decision needs your approval."

In Chat — BCOS speaks first:
  "I noticed your margin dipped below 18% for the first time in 3 months.
   Want me to investigate?"

For Big Decisions — Approval Gate:
  [Approve] [Reject] [Ask me more]

Every Friday — Executive Report:
  Full PDF: decisions made, opportunities found, next week priorities.
```

### Tech Stack — v1.0
```
Language:   Python 3.11+
UI:         Streamlit (Glassmorphism dark theme)
AI Brain:   Gemma via Ollama (local)
Database:   SQLite
Scheduler:  Python schedule + threading
PDF:        ReportLab
Charts:     Plotly
```

### v1.0 Success Criteria
- [ ] Morning briefing appears at 8am without owner asking
- [ ] Onboarding flow completes in < 5 minutes
- [ ] Chat responds with evidence-backed answers
- [ ] Approval gate fires for decisions > ₹2,00,000
- [ ] Live work log shows each cognitive step in real time
- [ ] Executive report PDF downloads correctly
- [ ] Business DNA profile stored and loaded on next session

---

---

# 🔬 v1.5 — `Startup Alpha`
## Financial Intelligence + Real-World Safety Layers

> **Goal:** BCOS is safe to use with real business data. Handles real financial edge cases.
> **Phases Covered:** Phase 5a → 5f
> **Timeline Estimate:** Weeks 8–13
> **Built on top of:** v1.0

---

### What Gets Added

| Layer | Feature | Why It Matters |
|---|---|---|
| **Layer 16** | Outcome Feedback Loop | Asks owner "what happened?" 2 weeks after every decision |
| **Layer 17** | Cash Runway Engine | Tells owner how many months of cash remain |
| **Layer 18** | Goal Validity Engine | Flags if target margin is unrealistic vs. industry peers |
| **Layer 19** | Stress Testing Module | Every recommendation tested under 3 failure scenarios |
| **Layer 20** | Crisis Early Warning System | Detects the trajectory toward emergency — weeks early |
| **Layer 21** | Task Monitor v1.5 | Statistical z-score anomaly detection on confidence history |

### New Owner Experiences — v1.5

**Cash Runway in Morning Briefing:**
```
"You have 2.4 months of cash runway at current burn rate.
 Zero-cash date: 3 October 2026.
 I have switched to Pre-Emergency mode."
```

**Goal Validity Check:**
```
"Your target margin is 40%. The retail industry average is 16%.
 Your best-ever margin was 22%.
 I recommend setting an interim target of 24% first."
```

**Stress Test in Reasoning Trace:**
```
stress_tests: [
  { scenario: "revenue_shock_20%",  result: "PASS" },
  { scenario: "cost_spike_15%",     result: "FAIL → plan revised" },
  { scenario: "liquidity_delay_45d",result: "PASS" }
]
```

**Crisis Early Warning:**
```
"⚠️ Yellow Alert: Your margin has declined for 3 consecutive weeks.
 You are not in Emergency yet — but the trajectory says you will be
 in approximately 4 weeks if this continues.
 I'm running a root-cause investigation now."
```

**Outcome Feedback Loop:**
```
[2 weeks after a decision]
BCOS: "Two weeks ago you approved the supplier renegotiation.
       What happened?
       [✅ Succeeded] [⚠️ Partially] [❌ Failed]"
```

### New Operating Mode Added
```
Normal        → Standard advisory
Pre-Emergency → ⚠️ Yellow Alert active. Cost reviews prioritised.
Emergency     → Cash preservation only. All expansion blocked.
Recovery      → Margin rebuild. No new debt.
Growth        → Aggressive metrics allowed.
```

### Tech Stack — v1.5
```
(Same as v1.0, plus:)
Cloud option: Gemini API (owner can switch from local Gemma)
Hosting:      Can run on a small VPS or cloud VM
```

### v1.5 Success Criteria
- [ ] Cash runway appears in morning briefing
- [ ] Goal Validity Engine flags unrealistic target (40% in retail)
- [ ] Stress testing auto-runs on every recommendation
- [ ] Yellow Alert fires after 3 weeks of margin decline
- [ ] Outcome feedback prompt appears 14 days after approval
- [ ] Task Monitor z-score anomaly detection replaces hard-coded thresholds
- [ ] Pre-Emergency mode activates when cash runway < 3 months

---

---

# 🏢 v2.0 — `Enterprise`
## Full EOK Kernel + Advanced Intelligence Layers

> **Goal:** BCOS is a full Business OS — not just an advisor. Industry-aware, competitor-aware, owner-bias-aware.
> **Phases Covered:** Phase 3 + Phase 4 + Phase 5g → 5k
> **Timeline Estimate:** Months 4–9
> **Built on top of:** v1.5

---

### What Gets Added

| Layer | Feature | What It Unlocks |
|---|---|---|
| **Phase 3.1** | Dynamic Trust Engine | Evidence source reliability evolves after every cycle |
| **Phase 3.2** | Business Lifecycle Engine | Stage change auto-detected → all thresholds update |
| **Phase 3.3** | Skills Layer | Gemma selects domain skill before reasoning |
| **Phase 3.4** | External Knowledge Router | Real-time: govt subsidies, market prices, competitor news |
| **Phase 4.1** | Industry Plugins | Retail / Healthcare / Manufacturing / Restaurant configs |
| **Phase 4.2** | REST API | Flutter / Web frontends can connect |
| **Layer 22** | Break-Even Engine | Break-even date + units in every morning briefing |
| **Layer 23** | Working Capital Cycle | DIO + DSO + DPO → cash conversion cycle |
| **Layer 24** | Tax & Regulatory Calendar | GST / advance tax / TDS deadlines in briefing |
| **Layer 25** | Peer Cohort Benchmarking | Benchmarks by industry + stage + revenue band + city tier |
| **Layer 26** | Owner Bias Detection | Watches owner's decision patterns → Blind Spot Alerts |
| **Layer 27** | Competitor Intelligence | CMO persona gets real competitor signals |

### New Owner Experiences — v2.0

**Peer Cohort Benchmarking:**
```
Old: "Retail industry avg margin: 20%"
New: "Your cohort (Retail / Operations / ₹30–50L / Tier 2 city):
      avg margin 16.4%. You are performing above your peer group."
```

**Owner Bias Detection:**
```
BCOS: "I've noticed you have declined supplier renegotiation 3 times in a row.
       Businesses at your stage that accepted this recommendation
       saw an average margin improvement of 1.2%.
       Want me to explain why I keep recommending it?"
```

**Tax Calendar in Briefing:**
```
"⚠️ GST filing deadline: Tomorrow (20th).
   Advance Tax Q2: September 15 — 8 weeks away.
   I recommend reviewing your advance tax estimate this week."
```

**Break-Even in Briefing:**
```
"Break-Even Revenue: ₹3,82,000/month
 Current Revenue:    ₹3,12,000/month
 Months to BEP:      Approx. 2.4 months at current growth rate"
```

**Working Capital:**
```
"Your Cash Conversion Cycle: 48 days
 Reducing your DSO by 10 days would free ₹40,000 in cash immediately.
 Recommended: Offer 2% early payment discount to top 5 customers."
```

### Tech Stack — v2.0
```
Language:   Python 3.11+
UI:         FastAPI (backend) + React (frontend)
AI Brain:   Gemini API (cloud) — option to stay on local Gemma
Database:   PostgreSQL
Scheduler:  Celery + Redis
PDF:        ReportLab
Charts:     Plotly / Recharts
API:        REST + WebSocket (live work log streaming)
Hosting:    Cloud VM or managed service (AWS / GCP / Azure)
```

### v2.0 Success Criteria
- [ ] Industry plugin loads correctly and changes KPI thresholds
- [ ] REST API responds to `/advisory` with full reasoning trace
- [ ] External Knowledge Router fetches a live subsidy announcement
- [ ] Break-even date appears in briefing for Launch-stage businesses
- [ ] GST filing reminder fires 7 days and 2 days before deadline
- [ ] Peer cohort benchmark is more specific than generic industry average
- [ ] Owner Bias Alert fires after 4 rejections of same decision category
- [ ] Cash Conversion Cycle recommendation appears in CFO debate output
- [ ] Lifecycle stage auto-promotes when revenue doubles

---

---

# 🌐 v3.0 — `Platform`
## Multi-tenant SaaS + Mobile + Industry Marketplace

> **Goal:** BCOS runs as a full SaaS product. Multiple business owners. Multiple industries.
> **Phases Covered:** Phase 5l + Platform infrastructure
> **Timeline Estimate:** Months 10–18
> **Built on top of:** v2.0

---

### What Gets Added

| Layer | Feature | What It Unlocks |
|---|---|---|
| **Layer 28** | Seasonal Learning Engine | Business-specific seasonal patterns from own data |
| **Layer 29** | Customer Churn Signal Engine | Churn detection without a CRM |
| **Layer 30** | Multi-Owner Role Access | Partners, accountants, managers — role-based views |
| **Task Monitor v3.0** | Trained cycle classifier | Small ML model on 6+ months of real BCOS cycle data |
| **Platform** | Multi-tenant architecture | Isolated data per business, shared infrastructure |
| **Platform** | Flutter mobile app | BCOS morning briefing + approvals on mobile |
| **Platform** | Industry Marketplace | Community-contributed plugins per industry |
| **Platform** | Anonymous cohort data | Real peer benchmarks from actual BCOS businesses |

### New Owner Experiences — v3.0

**Multi-Owner Roles:**
```
Owner:      Full access. Sets DNA. Approves all decisions.
Partner:    Full access. Can approve. Cannot change DNA.
Accountant: Read-only. Views reports + reasoning traces.
Manager:    Briefing-only. Cannot approve decisions.

High-stakes decisions (>₹5L): require 2-person approval.
```

**Seasonal Learning:**
```
"Your data shows June is historically your weakest month (-18%).
 You are entering June in 3 weeks.
 I recommend pre-building stock now and reducing new hiring plans."
```

**Churn Signal:**
```
Churn Signal Score: 74/100 (High Risk)
→ Revenue per transaction has declined 3 months in a row
→ Revenue volatility spiked this month
→ Hypothesis: Customer Churn promoted to Primary Hypothesis
→ CMO alerted. Retention campaign in Executive Calendar.
```

**Mobile App:**
```
Push notification at 8am: "Your morning briefing is ready."
One-tap: Approve / Reject decisions
One-tap: View reasoning trace
One-tap: Chat with BCOS
```

### Tech Stack — v3.0
```
Language:     Python 3.11+ (backend) + Dart (Flutter mobile)
UI:           FastAPI + React (web) + Flutter (mobile)
AI Brain:     Gemini API (cloud, fine-tuned BCOS prompts)
Database:     PostgreSQL (multi-tenant, row-level security)
Scheduler:    Celery + Redis
Cache:        Redis
Message Bus:  Apache Kafka or Redis Streams (high-volume event bus)
Auth:         OAuth2 / JWT + Role-Based Access Control
Hosting:      Kubernetes (auto-scaling) on GCP / AWS
Storage:      Cloud Storage (PDFs, reports, session data)
```

### v3.0 Success Criteria
- [ ] Two separate businesses on same server with fully isolated data
- [ ] Flutter mobile app shows morning briefing and accepts approvals
- [ ] Partner can approve a decision but cannot change DNA profile
- [ ] Seasonal index overrides generic festival assumptions
- [ ] Churn signal score rises above 60 on declining revenue-per-transaction
- [ ] Industry Marketplace shows ≥ 3 community plugins
- [ ] Task Monitor classifier trained on real data outperforms rule-based on recall
- [ ] Anonymous peer cohort benchmarks drawn from real BCOS businesses

---

---

# 📦 Complete Phase-to-Version Map

```
MVP (Weeks 1–3)
  Phase 0   → Project structure
  Phase 1a  → Workspace + Tool Registry + Goal Gap Engine
  Phase 1b  → Hypothesis + Evidence + Fusion
  Phase 1c  → Committee Debate + Recursive Reflection
  Phase 1d  → Confidence Loop + Governance Engine
  Phase 1e  → Learning Engine + 5 Memory Types
  Phase 1f  → Task Monitor Agent (MVP rule engine)

v1.0 (Weeks 4–7)
  Phase 2a  → Owner Onboarding
  Phase 2b  → Morning Briefing
  Phase 2c  → Chat Interface
  Phase 2d  → Human Approval Gate
  Phase 2e  → Live Work Log
  Phase 2f  → Executive Report + PDF

v1.5 (Weeks 8–13)
  Phase 5a  → Cash Runway Engine + Goal Validity Engine
  Phase 5b  → Outcome Feedback Loop
  Phase 5c  → Stress Testing Module
  Phase 5d  → Crisis Early Warning System
  Phase 5e  → Break-Even Engine + Working Capital Engine
  Phase 5f  → Tax & Regulatory Calendar
  + Task Monitor v1.5 (z-score statistical layer)

v2.0 (Months 4–9)
  Phase 3.1 → Dynamic Trust Engine
  Phase 3.2 → Business Lifecycle Engine
  Phase 3.3 → Skills Layer
  Phase 3.4 → External Knowledge Router
  Phase 4.1 → Industry Plugins
  Phase 4.2 → REST API
  Phase 5g  → Competitor Intelligence Module
  Phase 5h  → Peer Cohort Benchmarking Engine
  Phase 5i  → Owner Bias Detection Engine
  Phase 5j  → (deferred to v3.0)
  Phase 5k  → (deferred to v3.0)
  + FastAPI + React frontend migration

v3.0 (Months 10–18)
  Phase 5j  → Seasonal Learning Engine
  Phase 5k  → Customer Churn Signal Engine
  Phase 5l  → Multi-Owner Role Access
  + Flutter mobile app
  + Multi-tenant architecture
  + Industry Marketplace
  + Task Monitor v3.0 (trained classifier)
```

---

# ⚙️ Tech Stack Evolution

| Layer | MVP | v1.0 | v1.5 | v2.0 | v3.0 |
|---|---|---|---|---|---|
| **UI** | Terminal | Streamlit | Streamlit | FastAPI + React | FastAPI + React + Flutter |
| **AI Brain** | Gemma/Ollama | Gemma/Ollama | Gemma or Gemini | Gemini API | Gemini API (fine-tuned) |
| **Database** | In-memory | SQLite | SQLite | PostgreSQL | PostgreSQL (multi-tenant) |
| **Scheduler** | None | Python schedule | Python schedule | Celery + Redis | Celery + Redis |
| **Message Bus** | Event Bus (in-memory) | Event Bus | Event Bus | Event Bus | Kafka / Redis Streams |
| **API** | None | None | None | REST + WebSocket | REST + WebSocket |
| **Auth** | None | None | None | JWT | OAuth2 + RBAC |
| **Hosting** | Local | Local | Local / VPS | Cloud VM | Kubernetes |
| **Task Monitor** | Rule engine | Rule engine | Rule + z-score | Rule + z-score | Rule + z-score + classifier |

---

# 🧠 Intelligence Layer Rollout

| Layer | Name | Introduced In |
|---|---|---|
| 1–15 | Cognitive Workspace → Reasoning Trace | MVP |
| Task Monitor (MVP) | Rule-based monitoring | MVP (Phase 1f) |
| 16 | Outcome Feedback Loop | v1.5 |
| 17 | Cash Runway Engine | v1.5 |
| 18 | Goal Validity Engine | v1.5 |
| 19 | Stress Testing Module | v1.5 |
| 20 | Crisis Early Warning System | v1.5 |
| Task Monitor (v1.5) | Z-score anomaly detection | v1.5 |
| 21 | Competitor Intelligence | v2.0 |
| 22 | Break-Even Engine | v2.0 |
| 23 | Working Capital Cycle Engine | v2.0 |
| 24 | Tax & Regulatory Calendar | v2.0 |
| 25 | Peer Cohort Benchmarking | v2.0 |
| 26 | Owner Bias Detection | v2.0 |
| 27 | Multi-Owner Role Access | v3.0 |
| 28 | Seasonal Learning Engine | v3.0 |
| 29 | Customer Churn Signal Engine | v3.0 |
| Task Monitor (v3.0) | Trained ML classifier | v3.0 |
| **Total** | **30 layers** | MVP → v3.0 |

---

# ✅ Master Verification Checklist

### MVP
- [ ] Cognitive loop runs end-to-end in terminal
- [ ] Reasoning Trace JSON is valid and complete
- [ ] Governance blocks a net-loss strategy
- [ ] Task Monitor emits `TASK_STUCK` on > 5 loops

### v1.0
- [ ] Morning briefing appears at 8am automatically
- [ ] Onboarding complete in < 5 minutes
- [ ] Approval gate fires for decisions > ₹2,00,000
- [ ] Live Work Log scrolls in real time
- [ ] PDF report downloads

### v1.5
- [ ] Cash runway appears in briefing
- [ ] Unrealistic goal (40% retail) flagged by Goal Validity Engine
- [ ] Stress test auto-runs on every recommendation
- [ ] Yellow Alert fires after 3 weeks of declining margin
- [ ] Outcome prompt fires 14 days after approval

### v2.0
- [ ] Industry plugin changes KPI thresholds correctly
- [ ] REST API returns reasoning trace at `/advisory`
- [ ] GST reminder fires 7 days before the 20th
- [ ] Peer cohort benchmark is more specific than generic
- [ ] Owner Bias Alert fires after 4 same-category rejections

### v3.0
- [ ] Two businesses on same server — data fully isolated
- [ ] Mobile app shows briefing + approves decisions
- [ ] Seasonal index overrides festival calendar
- [ ] Churn signal rises on declining revenue per transaction
- [ ] Multi-owner: accountant cannot approve decisions

---

## 📂 Linked Documents

| Document | Purpose |
|---|---|
| [`bcos_architecture_overview.md`](./bcos_architecture_overview.md) | Complete system architecture — all 30 intelligence layers |
| [`bcos_easy_arc.md`](./bcos_easy_arc.md) | Quick reference — data flow, EOK, file structure |
| [`bcos_implementation_plan.md`](./bcos_implementation_plan.md) | Step-by-step build instructions per phase |
| [`bcos_task_monitor_spec.md`](./bcos_task_monitor_spec.md) | Full spec for the Task Monitor Agent (our own monitoring model) |

---

*Last updated: July 2026 · Version 1.0*
*Status: Living document — updated after each version ships*
