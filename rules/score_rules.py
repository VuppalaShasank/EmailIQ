"""
Canonical professionalism score rules.
Imported by: src/pipeline/score_engine.py
DO NOT put scoring logic in the Streamlit layer.

Formula: score = max(0, 100 - sum(deductions))
Each deduction = max_points × (confidence / 100)
"""


# ---------------------------------------------------------------------------
# Deduction table (from project specification §7.3)
# ---------------------------------------------------------------------------

DEDUCTION_TABLE = {
    "politeness": {
        "impolite": 25,
    },
    "tone": {
        "aggressive": 20,
        "frustrated": 10,
    },
    "passive_aggressive": {
        "passive_aggressive": 20,
    },
    "sarcasm": {
        "sarcastic": 20,
    },
    "urgency": {
        "high": 10,
    },
}


# ---------------------------------------------------------------------------
# Score bands
# ---------------------------------------------------------------------------

SCORE_BANDS = [
    (85, 100, "Excellent"),
    (65,  84, "Acceptable"),
    (40,  64, "Needs Improvement"),
    (0,   39, "Poor"),
]


def get_band(score: int) -> str:
    """Map a 0-100 score to its band label."""
    for low, high, label in SCORE_BANDS:
        if low <= score <= high:
            return label
    return "Poor"
