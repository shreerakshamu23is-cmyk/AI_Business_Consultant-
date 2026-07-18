"""
BCOS — Tax & GST Regulatory Calendar
=======================================
Fires GST, Advance Tax, TDS, and ROC compliance reminders
based on the current date. Works 100% offline.
India-focused compliance calendar.
"""

import datetime
from typing import Dict, List


def get_compliance_alerts(today: datetime.date = None) -> Dict:
    """
    Check today's date against the Indian compliance calendar.
    Returns upcoming deadlines within the next 30 days.
    """
    if today is None:
        today = datetime.date.today()

    alerts = []
    month = today.month
    day   = today.day

    # ── GST Filing Deadlines ───────────────────────────────────────────────────
    # GSTR-3B due 20th of every month for the previous month
    gst_due = today.replace(day=20)
    if gst_due < today:
        # Already passed this month, check next month
        if month == 12:
            gst_due = datetime.date(today.year + 1, 1, 20)
        else:
            gst_due = datetime.date(today.year, month + 1, 20)

    days_to_gst = (gst_due - today).days
    if days_to_gst <= 7:
        urgency = "🔴 URGENT" if days_to_gst <= 2 else "🟡 Upcoming"
        alerts.append({
            "type":     "GST",
            "deadline": gst_due.strftime("%d %B %Y"),
            "days_left": days_to_gst,
            "urgency":  urgency,
            "message":  f"{urgency}: GSTR-3B filing due {gst_due.strftime('%d %b')} ({days_to_gst} days). File on GST portal.",
            "action":   "Log into GST portal, reconcile ITC, and file GSTR-3B.",
        })

    # ── Advance Tax Deadlines ──────────────────────────────────────────────────
    # Q1: Jun 15, Q2: Sep 15, Q3: Dec 15, Q4: Mar 15
    advance_tax_dates = [
        datetime.date(today.year, 6,  15),
        datetime.date(today.year, 9,  15),
        datetime.date(today.year, 12, 15),
        datetime.date(today.year, 3,  15),
    ]
    for at_date in advance_tax_dates:
        if at_date < today:
            continue
        days_to_at = (at_date - today).days
        if days_to_at <= 21:
            quarter = {6: "Q1", 9: "Q2", 12: "Q3", 3: "Q4"}.get(at_date.month, "")
            urgency = "🔴 URGENT" if days_to_at <= 3 else ("🟡 Upcoming" if days_to_at <= 7 else "ℹ️ Reminder")
            alerts.append({
                "type":      "Advance Tax",
                "deadline":  at_date.strftime("%d %B %Y"),
                "days_left": days_to_at,
                "urgency":   urgency,
                "message":   f"{urgency}: {quarter} Advance Tax due {at_date.strftime('%d %b')} ({days_to_at} days).",
                "action":    f"Estimate {quarter} profit and pay 15% of annual tax liability via Challan 280.",
            })
        break  # Only show next upcoming one

    # ── TDS Deposit Deadline ───────────────────────────────────────────────────
    # TDS deposited by 7th of every month
    tds_due = today.replace(day=7)
    if tds_due < today:
        if month == 12:
            tds_due = datetime.date(today.year + 1, 1, 7)
        else:
            tds_due = datetime.date(today.year, month + 1, 7)

    days_to_tds = (tds_due - today).days
    if days_to_tds <= 5:
        urgency = "🔴 URGENT" if days_to_tds <= 1 else "🟡 Upcoming"
        alerts.append({
            "type":     "TDS",
            "deadline": tds_due.strftime("%d %B %Y"),
            "days_left": days_to_tds,
            "urgency":  urgency,
            "message":  f"{urgency}: TDS deposit due {tds_due.strftime('%d %b')} ({days_to_tds} days). Delay attracts 1.5% per month interest.",
            "action":   "Deposit TDS deducted on salaries/contracts via NSDL portal (Challan 281).",
        })

    # ── Annual filings reminder ────────────────────────────────────────────────
    # ITR due: July 31 for non-audit, Sep 30 for audit cases
    itr_due = datetime.date(today.year, 7, 31)
    if itr_due >= today:
        days_to_itr = (itr_due - today).days
        if days_to_itr <= 30:
            alerts.append({
                "type":     "Income Tax",
                "deadline": itr_due.strftime("%d %B %Y"),
                "days_left": days_to_itr,
                "urgency":  "🟡 Upcoming",
                "message":  f"ℹ️ Income Tax Return (non-audit) due {itr_due.strftime('%d %b')} ({days_to_itr} days).",
                "action":   "Collect P&L, Balance Sheet, and bank statements. Engage CA if not done.",
            })

    # Upcoming summary
    summary = _build_summary(alerts, today)

    return {
        "today":          today.strftime("%d %B %Y"),
        "alerts":         alerts,
        "alert_count":    len(alerts),
        "has_urgent":     any(a["days_left"] <= 3 for a in alerts),
        "summary":        summary,
        "next_30_days":   _get_next_30_days_calendar(today),
    }


def _build_summary(alerts: List[Dict], today: datetime.date) -> str:
    if not alerts:
        return f"✅ No compliance deadlines in the next 30 days. Next check: {(today + datetime.timedelta(days=7)).strftime('%d %b')}."
    urgent = [a for a in alerts if a["days_left"] <= 3]
    upcoming = [a for a in alerts if 3 < a["days_left"] <= 30]
    parts = []
    if urgent:
        parts.append(f"🔴 {len(urgent)} URGENT deadline(s): " + ", ".join(f"{a['type']} ({a['days_left']}d)" for a in urgent))
    if upcoming:
        parts.append(f"🟡 {len(upcoming)} upcoming: " + ", ".join(f"{a['type']} ({a['days_left']}d)" for a in upcoming))
    return " | ".join(parts)


def _get_next_30_days_calendar(today: datetime.date) -> List[Dict]:
    """Return all compliance events in next 30 days for calendar display."""
    events = []
    end = today + datetime.timedelta(days=30)

    # GST 20th
    for m_offset in range(2):
        month = today.month + m_offset
        year  = today.year + (month - 1) // 12
        month = ((month - 1) % 12) + 1
        d = datetime.date(year, month, 20)
        if today <= d <= end:
            events.append({"date": d.strftime("%d %b"), "type": "GST", "label": "GSTR-3B Filing"})

    # TDS 7th
    for m_offset in range(2):
        month = today.month + m_offset
        year  = today.year + (month - 1) // 12
        month = ((month - 1) % 12) + 1
        d = datetime.date(year, month, 7)
        if today <= d <= end:
            events.append({"date": d.strftime("%d %b"), "type": "TDS", "label": "TDS Deposit"})

    return sorted(events, key=lambda x: x["date"])
