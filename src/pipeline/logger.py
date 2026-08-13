"""
CSV logger for analysis results.
Appends one row per EmailIQ.process() call to logs/analysis_log.csv.
Creates the CSV with header on first run.
"""

import csv
import hashlib
import json
import os
from datetime import datetime


LOG_PATH = "logs/analysis_log.csv"

COLUMNS = [
    "timestamp",
    "text_hash",
    "politeness",
    "politeness_conf",
    "tone",
    "tone_conf",
    "sarcasm",
    "sarcasm_conf",
    "passive_aggressive",
    "pa_conf",
    "intent",
    "intent_conf",
    "urgency",
    "urgency_conf",
    "power_dynamic",
    "pd_conf",
    "professionalism_score",
    "score_band",
    "risk_flags",
    "subject_line",
]


class AnalysisLogger:

    def __init__(self):
        os.makedirs("logs", exist_ok=True)
        if not os.path.exists(LOG_PATH):
            with open(LOG_PATH, "w", newline="", encoding="utf-8") as f:
                csv.DictWriter(f, fieldnames=COLUMNS).writeheader()

    def log(
        self,
        text: str,
        analysis: dict,
        score: int,
        band: str,
        risk_flags: list,
        subject: str,
    ):
        """Append one analysis row to the CSV log."""

        row = {
            "timestamp":            datetime.now().isoformat(),
            "text_hash":            hashlib.md5(text.encode()).hexdigest()[:12],
            "politeness":           analysis["politeness"]["label"],
            "politeness_conf":      analysis["politeness"]["confidence"],
            "tone":                 analysis["tone"]["label"],
            "tone_conf":            analysis["tone"]["confidence"],
            "sarcasm":              analysis["sarcasm"]["label"],
            "sarcasm_conf":         analysis["sarcasm"]["confidence"],
            "passive_aggressive":   analysis["passive_aggressive"]["label"],
            "pa_conf":              analysis["passive_aggressive"]["confidence"],
            "intent":               analysis["intent"]["label"],
            "intent_conf":          analysis["intent"]["confidence"],
            "urgency":              analysis["urgency"]["label"],
            "urgency_conf":         analysis["urgency"]["confidence"],
            "power_dynamic":        analysis["power_dynamic"]["label"],
            "pd_conf":              analysis["power_dynamic"]["confidence"],
            "professionalism_score": score,
            "score_band":           band,
            "risk_flags":           json.dumps([r["flag"] for r in risk_flags]),
            "subject_line":         subject,
        }

        with open(LOG_PATH, "a", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=COLUMNS).writerow(row)
