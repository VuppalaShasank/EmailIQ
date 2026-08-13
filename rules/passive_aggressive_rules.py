"""
Canonical passive-aggressive detection rules.
Imported by: label_generation/generate_pa_labels.py, src/pipeline/email_analyzer.py
DO NOT DUPLICATE this logic elsewhere.
"""

import re


# ---------------------------------------------------------------------------
# Tier 1: Exact phrase matching for known PA markers
# ---------------------------------------------------------------------------

TIER1_PHRASES = [
    "as per my last email",
    "friendly reminder",
    "going forward",
    "per my previous",
    "as I mentioned",
    "not sure if you saw my last",
    "circling back",
    "just wanted to follow up again",
    "for your reference",
    "as previously discussed",
    "per our conversation",
    "kindly note",
    "I trust this is clear",
    "I'll leave that with you",
    "feel free to let me know",
    "whenever you get a chance",
    "no worries",
    "as requested",
    "noted",
    "sure, no problem",
    "I thought I made it clear",
    "I would have thought",
    "since you haven't responded",
    "I'll take that as a no",
    "still waiting",
    "disappointing",
    "was promised",
    "asked three times",
    "would have arrived by now",
    "isn't a priority",
    "finally responding",
    "ever be acknowledged",
    "stop assuming",
]


# ---------------------------------------------------------------------------
# Tier 2: Regex pattern matching for subtle expressions
# ---------------------------------------------------------------------------

TIER2_PATTERNS = [
    re.compile(
        r"haven't heard back.{0,60}(last|previous|my).{0,30}(message|email|time)",
        re.IGNORECASE,
    ),
    re.compile(
        r"I imagine.{0,40}(busy|overwhelmed|occupied)",
        re.IGNORECASE,
    ),
    re.compile(
        r"(three|3|multiple|several).{0,30}(email|message|follow.?up)",
        re.IGNORECASE,
    ),
    re.compile(
        r"(clearly|apparently|obviously).{0,30}(not|didn't|haven't|no one)",
        re.IGNORECASE,
    ),
    re.compile(
        r"I would have (thought|expected|assumed)",
        re.IGNORECASE,
    ),
    re.compile(
        r"since (you|no one).{0,30}(responded|replied|answered)",
        re.IGNORECASE,
    ),
    re.compile(
        r"(again|once more).{0,30}(asking|requesting|following up)",
        re.IGNORECASE,
    ),
    re.compile(
        r"(multiple|several|repeated).{0,30}(reminders|requests|times)",
        re.IGNORECASE,
    ),
]


# ---------------------------------------------------------------------------
# Soft signal accumulation
# ---------------------------------------------------------------------------

def accumulate_pa_score(text: str):
    """
    Counts Tier 1 hits (each = 0.30) and Tier 2 hits (each = 0.40).
    Caps total confidence at 0.95.
    If >= 1 signal fires, returns ("passive_aggressive", confidence).
    Otherwise returns ("neutral", 0.90).

    Used for rule-engine override in email_analyzer.py.
    """
    score = 0.0
    text_lower = text.lower()

    for phrase in TIER1_PHRASES:
        if phrase in text_lower:
            score += 0.30

    for pattern in TIER2_PATTERNS:
        if pattern.search(text):
            score += 0.40

    score = min(score, 0.95)

    if score >= 0.30:
        return "passive_aggressive", score
    else:
        return "neutral", 0.90
