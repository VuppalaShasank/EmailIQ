"""
Risk flag computation — 6 cross-signal rules from project specification §7.4.
Each rule maps a combination of detected signals to an organisational risk category.
"""


_RULES = [
    {
        "condition": lambda a: (
            a["tone"]["label"] == "aggressive"
            and a["power_dynamic"]["label"] == "downward"
        ),
        "level": "HIGH",
        "flag": "Potential Hostile Workplace Communication",
    },
    {
        "condition": lambda a: (
            a["urgency"]["label"] == "high"
            and a["tone"]["label"] == "frustrated"
        ),
        "level": "MEDIUM",
        "flag": "Burnout Signal",
    },
    {
        "condition": lambda a: (
            a["passive_aggressive"]["label"] == "passive_aggressive"
            and a["politeness"]["label"] == "impolite"
        ),
        "level": "MEDIUM",
        "flag": "Escalation Risk",
    },
    {
        "condition": lambda a: (
            a["sarcasm"]["label"] == "sarcastic"
            and a["power_dynamic"]["label"] == "downward"
        ),
        "level": "HIGH",
        "flag": "Condescending Communication",
    },
    {
        "condition": lambda a: (
            a["passive_aggressive"]["label"] == "passive_aggressive"
            and a["power_dynamic"]["label"] == "upward"
        ),
        "level": "LOW",
        "flag": "Career Risk",
    },
    {
        "condition": lambda a: (
            a["passive_aggressive"]["label"] == "passive_aggressive"
            and a["politeness"]["label"] == "polite"
        ),
        "level": "MEDIUM",
        "flag": "Covert Passive-Aggression",
    },
]


def compute_risk_flags(analysis: dict) -> list:
    """
    Evaluate all 6 risk rules against analysis results.

    Args:
        analysis: dict of {task: {"label": str, "confidence": float}}

    Returns:
        list of {"level": "HIGH"|"MEDIUM"|"LOW", "flag": str}
        Empty list if no flags triggered.
    """
    flags = []

    for rule in _RULES:
        try:
            if rule["condition"](analysis):
                flags.append({
                    "level": rule["level"],
                    "flag":  rule["flag"],
                })
        except KeyError:
            continue

    return flags
