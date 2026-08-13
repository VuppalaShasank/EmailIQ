"""
Canonical rewrite guidance rules.
Imported by: src/pipeline/email_rewriter.py
DO NOT DUPLICATE this logic elsewhere.
"""


# ---------------------------------------------------------------------------
# Rewrite constraints
# ---------------------------------------------------------------------------

REWRITE_CONSTRAINTS = [
    "Preserve the original intent and factual content exactly.",
    "Do not add information that was not in the original email.",
    "Remove sarcastic expressions and replace with direct, neutral language.",
    "Remove passive-aggressive phrases and replace with explicit, polite requests.",
    "Match the urgency level: high urgency emails should remain prompt but respectful.",
    "Do not over-formalize: keep the register natural for professional business email.",
    "Keep length similar to the original. Do not pad unnecessarily.",
    "Return only the rewritten email body. No commentary or preamble.",
]


# ---------------------------------------------------------------------------
# Power-dynamic-aware guidance
# ---------------------------------------------------------------------------

POWER_GUIDANCE = {
    "upward":   "The recipient is a superior. Use deferential and respectful framing.",
    "downward": "The recipient is a subordinate. Be professional, clear, and non-commanding.",
    "peer":     "The recipient is a peer. Use collegial, collaborative language.",
}


# ---------------------------------------------------------------------------
# Urgency-aware guidance
# ---------------------------------------------------------------------------

URGENCY_GUIDANCE = {
    "high":   "Maintain a prompt and clear tone. Preserve the urgency, but remove aggression.",
    "medium": "Keep a professional but timely tone.",
    "low":    "Relaxed, professional tone is appropriate.",
}
