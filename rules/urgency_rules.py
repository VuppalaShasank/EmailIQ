"""
Canonical urgency classification rules.
Imported by: label_generation/generate_urgency_labels.py
DO NOT DUPLICATE this logic elsewhere.
"""


# ---------------------------------------------------------------------------
# Urgency keyword lists
# ---------------------------------------------------------------------------

HIGH_URGENCY = [
    "asap",
    "immediately",
    "urgent",
    "critical",
    "right now",
    "no more delays",
    "as soon as possible",
    "right away",
    "end of day",
    "eod",
    "today",
    "tonight",
    "this afternoon",
    "do it now",
    "drop everything",
    "top priority",
]

MEDIUM_URGENCY = [
    "soon",
    "when possible",
    "at your earliest convenience",
    "by tomorrow",
    "this week",
    "shortly",
    "in the next few days",
    "please prioritize",
    "timely",
    "without further delay",
]


# ---------------------------------------------------------------------------
# Urgency classification function
# ---------------------------------------------------------------------------

def classify_urgency(text: str):
    """Returns ('high', conf) or ('medium', conf) or ('low', conf)."""
    text_lower = text.lower()

    for kw in HIGH_URGENCY:
        if kw in text_lower:
            return "high", 0.95

    for kw in MEDIUM_URGENCY:
        if kw in text_lower:
            return "medium", 0.85

    return "low", 0.0
