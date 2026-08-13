"""
Professionalism score computation.
Imports scoring rules from rules/score_rules.py.
NO scoring logic is defined here — only the computation engine.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from rules.score_rules import DEDUCTION_TABLE, get_band


def compute_score(analysis: dict) -> tuple:
    """
    Compute professionalism score using confidence-weighted deductions.

    Args:
        analysis: dict of {task: {"label": str, "confidence": float (0-100)}}

    Returns:
        (score: int, band: str) where band is Excellent/Acceptable/Needs Improvement/Poor
    """
    total_deduction = 0.0

    for task, label_deductions in DEDUCTION_TABLE.items():
        if task not in analysis:
            continue

        label = analysis[task]["label"]
        conf  = analysis[task]["confidence"]

        if label in label_deductions:
            max_ded = label_deductions[label]
            total_deduction += max_ded * (conf / 100)

    score = max(0, round(100 - total_deduction))
    return score, get_band(score)
