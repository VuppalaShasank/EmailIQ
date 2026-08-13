"""
Canonical power dynamic classification rules.
Imported by: label_generation/generate_power_labels.py
DO NOT DUPLICATE this logic elsewhere.
"""


# ---------------------------------------------------------------------------
# Power dynamic marker lists
# ---------------------------------------------------------------------------

UPWARD_MARKERS = [
    "I hope this is okay",
    "if you have a moment",
    "could you please",
    "at your discretion",
    "I wanted to check with you",
    "if that works for you",
    "with your permission",
    "I hope I'm not overstepping",
    "please let me know your thoughts",
    "I would appreciate your guidance",
    "would it be possible",
]

DOWNWARD_MARKERS = [
    "I need you to",
    "this is your responsibility",
    "I expect",
    "submit this",
    "I'm assigning",
    "you are required to",
    "make sure you",
    "ensure that you",
    "you must",
    "I'm asking you to",
    "complete this by",
    "you need to",
    "I need the",
    "failure to",
    "please prioritize this",
    "manager",
]

PEER_MARKERS = [
    "let's",
    "we should",
    "would you be up for",
    "collaboration",
    "together",
    "between us",
    "on our end",
    "our team",
    "let me know what you think",
    "happy to discuss",
    "what do you think",
    "shall we",
]


# ---------------------------------------------------------------------------
# Power dynamic classification function
# ---------------------------------------------------------------------------

def classify_power(text: str):
    """Returns ('upward', conf), ('downward', conf), or ('peer', conf) based on marker counts."""
    text_lower = text.lower()

    up   = sum(1 for m in UPWARD_MARKERS   if m in text_lower)
    down = sum(1 for m in DOWNWARD_MARKERS if m in text_lower)
    peer = sum(1 for m in PEER_MARKERS     if m in text_lower)

    counts = {"upward": up, "downward": down, "peer": peer}

    if max(counts.values()) == 0:
        return "peer", 0.0

    return max(counts, key=counts.get), 0.85
