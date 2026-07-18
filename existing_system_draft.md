# Existing System Draft — What It Was Doing

> This document captures the full behaviour of the previous codebase before it was wiped.
> The new target architecture is in `bcos_architecture_overview.md`.

---

## Stack

- Framework: Streamlit (Python web app)
- AI Brain: Gemma via Ollama (local LLM, HTTP call)
- Charts: Plotly Express + Plotly Graph Objects
- Data: Pandas DataFrames (CSV / Excel upload)
- PDF: ReportLab (custom PDF generation)
- Language: Python 3

---

## File Structure (Before Deletion)

`
app.py                        - Main Streamlit app (704 lines)
requirements.txt              - Python dependencies
Business_Report.pdf           - Sample generated report
test.py                       - Basic test runner
test_ollama.py                - Ollama connection test

ai/
  agent.py                    - AIBusinessEmployee class (full advisory cycle)
  alerts.py                   - Rule-based smart alerts
  benchmark.py                - Hardcoded industry benchmarks
  business_decisions.py       - Analyze a business question (rule-based)
  ceo_dashboard.py            - CEO status summary generator
  comparison.py               - Decision scenario comparison table
  decision_copilot.py         - Decision copilot facts engine
  decision_engine.py          - Rule-based recommendation generator
  executive_report.py         - Build executive report object
  explainability.py           - Why reasons + impact message
  forecast.py                 - 6-month forecast using avg growth rate
  gemma.py                    - ask_gemma() POST to Ollama API
  grade.py                    - Business grade calculator (A/B/C/D)
  governance.py               - BCOS_Governance class (budget/profit checks)
  health_score.py             - Health score 0-100 (margin + expense ratio)
  insights.py                 - Rule-based insights generator
  pdf_report.py               - PDF export using ReportLab
  prompts.py                  - Build business prompt string for Gemma
  risk_analysis.py            - Risk level: Low / Medium / High
  roadmap.py                  - 30/60/90-day action roadmap
  scorecard.py                - Strength, Weakness, Priority scorecard
  simulator.py                - What-If business simulator (pure math)

analytics/
  charts.py                   - (empty, planned)
  forecast.py                 - (empty, planned)
  kpi.py                      - (empty, planned)

dashboard/                    - (empty, planned)
data/
  sample_business_data.csv    - Default dataset (Month, Revenue, Expenses)
`

---

## What Each Module Was Doing (No AI, Pure Python)

### simulator.py - What-If Business Simulator
Pure math. Takes sliders from the UI and calculates projected financials.

  Inputs:  revenue, expenses, price_change%, expense_reduction%,
           employees, salary, loan, interest%, inventory_cost,
           marketing_budget, sales_growth%

  Logic:
    new_revenue  = revenue x (1 + price_change/100) x (1 + sales_growth/100)
    new_expenses = expenses x (1 - expense_reduction/100)
                 + (employees x salary)
                 + (loan x interest/100)
                 + inventory_cost + marketing_budget
    new_profit   = new_revenue - new_expenses
    new_margin   = (new_profit / new_revenue) x 100

  Outputs: Revenue, Expenses, Profit, Margin, Employee Cost, Loan Cost,
           Inventory Cost, Marketing Budget

### health_score.py - Business Health Score
Scores the business 0-100 based on two rules:
  - Margin < 5%  -> -35 points
  - Margin < 10% -> -20 points
  - Expense ratio > 80% -> -30 points
  - Expense ratio > 70% -> -15 points

### risk_analysis.py - Risk Level
  margin >= 20%  ->  Low Risk
  margin >= 10%  ->  Medium Risk
  else           ->  High Risk

### benchmark.py - Industry Benchmarks (Hardcoded)
  Retail:        Margin 20%, Health 75
  Manufacturing: Margin 18%, Health 72
  Restaurant:    Margin 12%, Health 68
  Healthcare:    Margin 25%, Health 82
  Technology:    Margin 30%, Health 85
  Other:         Margin 20%, Health 70

### scorecard.py - Executive Scorecard
Rule-based. Assigns:
  - Strength:  Profitability / Financial Health / Revenue Growth
  - Weakness:  High Expenses / Low Profit Margin / Marketing
  - Priority:  Reduce Costs / Increase Sales / Business Expansion

### alerts.py - Smart Alerts
Fires rule-based alerts:
  - margin < 15%                -> error: reduce costs or increase prices
  - expenses > 80% of revenue   -> warning: high expense ratio
  - health >= 80                -> success: excellent health
  - risk == High                -> error: high financial risk
  - profit > 500000             -> success: consider expansion

### insights.py - Business Insights
Rule-based text messages comparing current vs. simulated numbers:
  - margin > 30%  -> "Profit margin is excellent"
  - margin > 20%  -> "Profit margin is healthy"
  - expenses > 75% of revenue -> "Expenses consuming most revenue"
  - simulation profit > current profit -> "Simulation predicts higher profitability"
  - health >= 80  -> "Business health is excellent"
  - sim revenue > current revenue -> "Revenue is expected to increase"

### forecast.py - 6-Month Forecast
  - Calculates average monthly % change in Revenue and Expenses from CSV
  - Projects forward 6 months compounding that average growth rate
  - Returns DataFrame: Month / Revenue / Expenses / Profit / Margin

### grade.py - Business Grade
  Returns A / B / C / D rating based on health score + margin + risk.

### roadmap.py - 30/60/90 Day Roadmap
  - health < 60 -> "Reduce expenses", "Improve cash flow monitoring" (30 days)
  - Always:       "Optimize pricing", "Increase marketing efficiency" (60 days)
  - risk == Low -> "Evaluate expansion" (90 days)
  - else        -> "Strengthen stability before expansion" (90 days)

### comparison.py - Decision Comparison
  Simulates 3-4 scenarios side by side (price increase vs cost cut vs loan),
  returns a table, picks the scenario with the best profit.

### explainability.py - Why Explainability
  Generates plain-English reasons why recommendations were made
  + a single "impact" summary sentence.

### decision_engine.py - Recommendations
  Rule-based: generates recommendation strings based on margin, health, risk.

### ceo_dashboard.py - CEO Summary
  Returns 4 fields: Status, Growth potential, Top Risk, Best Action.

### governance.py - BCOS Governance (Financial Hard Rules)
  Class: BCOS_Governance(budget_cap=500000)
  Checks:
    - simulation profit < 0           -> FAIL (operational loss)
    - inventory + marketing > cap     -> FAIL (budget exceeded)
    - expenses / revenue > 85%        -> WARNING

---

## What Gemma Was Doing (AI Parts Only)

Gemma (local Ollama LLM) was called in 2 user-triggered scenarios only:

### 1. "Generate AI Business Report" Button
  - Builds a long prompt with all business context (revenue, profit, margin, health, risk, simulation)
  - Gemma writes a free-text executive strategy report
  - Output shown in UI + embedded in downloadable PDF

### 2. "Ask Gemma" Chat Box
  - User types any question about their business
  - System appends all business context + Decision Engine output as background
  - Gemma answers as "expert SME Business Consultant"

### agent.py - Full Advisory Cycle (separate class, not wired to main app.py)
  The AIBusinessEmployee class had this structured flow:
    Step 1: compile_dynamic_plan(query)
            -> Gemma generates a JSON task checklist (CFO/CMO/COO assignees)
    Step 2: run_tools()
            -> pure Python: simulator, health, risk, scorecard, benchmark
    Step 3: run_committee_debate(plan, evidence)
            -> Gemma plays CFO role -> opinion
            -> Gemma plays CMO role -> opinion
            -> Gemma plays COO role -> opinion
    Step 4: governance check
            -> BCOS_Governance.run_validation_checks()
    Step 5: execute_advisory_cycle()
            -> Gemma plays CEO, synthesizes all debate opinions
            -> Outputs JSON: strategy_summary, confidence_score,
               evidence_used, governance_status

---

## What the Streamlit UI Showed (Top to Bottom)

  Sidebar:
    - Business Name input
    - Industry dropdown (Retail/Manufacturing/Restaurant/Healthcare/Technology/Other)
    - CSV / Excel file uploader
    - What-If sliders: price change%, expense reduction%, employees,
      salary, loan amount, interest%, inventory cost, marketing budget, sales growth%

  Main Page:
    1.  4 metric cards: Revenue, Expenses, Profit, Margin
    2.  Health Score gauge chart (Plotly, 0-100, red/yellow/green)
    3.  Risk level indicator (Low/Medium/High)
    4.  Industry benchmark comparison (your margin vs industry avg)
    5.  Business grade (A/B/C/D)
    6.  Executive scorecard (Strength / Weakness / Priority)
    7.  AI Business Insights (rule-based text)
    8.  Decision Intelligence status message
    9.  AI Recommendations list
    10. Smart Alerts
    11. CEO Dashboard (4 metrics: Status, Growth, Risk, Action)
    12. Explainability ("Why are these recommendations generated?")
    13. Simulation results: current vs. predicted Revenue, Profit, Margin
    14. Expense breakdown (Employee / Loan / Inventory / Marketing)
    15. Revenue vs. Expenses vs. Profit line chart (Plotly)
    16. "Generate AI Business Report" button (calls Gemma)
    17. 6-Month Forecast line chart + expandable table
    18. Decision Comparison table (best scenario highlighted)
    19. 30/60/90-Day Roadmap (checklist format)
    20. Decision Copilot facts
    21. Chat box + "Ask Gemma" button

---

## What Was Planned But NOT Built (From bcos_architecture_overview.md)

  - Devil's Advocate persona in committee debate
  - Tool Registry (Gemma discovers tools dynamically, never hardcodes)
  - Memory system (Working / Long-term / Decision / Conversation / Business)
  - Workspace Versioning (v1 -> v2 -> v3 snapshots per reasoning cycle)
  - Evidence Fusion Engine (trust scoring, deduplication, contradiction detection)
  - Dynamic Confidence Loop (re-collect evidence if confidence < 80%)
  - Goal Gap Engine (current state vs. target state tracking)
  - Cognitive Event Bus (typed internal module messaging)
  - Business Operating Mode (Emergency / Growth / Recovery / Innovation)
  - Business Lifecycle Stage (Idea -> Launch -> Operations -> Scale -> Exit)
  - Recursive Reflection Engine (multi-pass Reason -> Critique -> Improve loop)
  - Structured Hypothesis Engine (root-cause generation before evidence)
  - Multi-session Memory persistence (owner returns days later, context restored)
  - Execution Layer (task calendar + owner notifications after decision approved)
  - External Knowledge Router (Govt/market/news/weather/maps/finance APIs)
  - Uncertainty Engine (asks owner for input when confidence is low)
  - AI State Machine (IDLE -> MONITORING -> INVESTIGATING -> DEBATING -> LEARNING)
  - Event Scheduler (hourly KPI pulse, daily opportunity scan, weekly report)
  - Human Approval Gate (pauses loop for high-stakes decisions)
  - Skills Layer (Gemma selects domain skill before reasoning: pricing/hiring/inventory)
  - Plugin Architecture (industry-specific KPI overrides: RetailPlugin, HealthcarePlugin)
  - REST API Layer (for future Flutter/Web frontend)
  - Business Knowledge Graph (entities as nodes: Customer->Sales->Revenue->Margin)
  - Goal Hierarchy (Mission -> Annual Goals -> Quarterly -> Monthly -> Daily Tasks)
  - Dynamic Trust Engine (evidence source reliability evolves after each cycle)
  - Failure Recovery (cached fallback when API/module fails)

---

*End of existing system documentation.*
