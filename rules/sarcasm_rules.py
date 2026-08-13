"""
Canonical sarcasm detection rules.
Imported by: label_generation/generate_sarcasm_labels.py, src/pipeline/email_analyzer.py
DO NOT DUPLICATE this logic elsewhere.
"""

import re


# ---------------------------------------------------------------------------
# Sarcasm marker phrases
# ---------------------------------------------------------------------------

SARCASM_MARKERS = [
    "great job",
    "oh what a surprise",
    "clearly you",
    "I'm sure you're aware",
    "as expected",
    "well done",
    "of course",
    "how convenient",
    "how surprising",
    "I'm shocked",
    "what a coincidence",
    "as usual",
    "per usual",
    "typical",
    "once again",
    "shocking",
    "colour me surprised",
    "obviously",
    "apparently",
    "mean different things",
    "different things to different people",
    "not everyone understands",
    "assuming that deadlines matter",
    "stop assuming",
    "whenever it becomes important enough",
    "glad someone remembered",
    "wasn't sure this would ever",
]


# ---------------------------------------------------------------------------
# Sarcasm regex patterns
# ---------------------------------------------------------------------------

SARCASM_PATTERNS = [
    re.compile(
        r"(great|wonderful|fantastic|amazing).{0,20}(job|work|effort|timing)",
        re.IGNORECASE,
    ),
    re.compile(
        r"oh.{0,10}(what|how).{0,15}(surprise|shock|coincidence)",
        re.IGNORECASE,
    ),
]


# ---------------------------------------------------------------------------
# Sarcasm detection function
# ---------------------------------------------------------------------------

def detect_sarcasm(text: str):
    """
    Counts marker hits (each = 0.25) and pattern hits (each = 0.30).
    Caps total confidence at 0.90.
    Returns ("sarcastic", confidence) if any hit, ("neutral", 0.95) otherwise.
    """
    score = 0.0
    text_lower = text.lower()

    for marker in SARCASM_MARKERS:
        if marker in text_lower:
            score += 0.25

    for pattern in SARCASM_PATTERNS:
        if pattern.search(text):
            score += 0.30

    score = min(score, 0.90)

    if score > 0:
        return "sarcastic", score
    else:
        return "neutral", 0.95
