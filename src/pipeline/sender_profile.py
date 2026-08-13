"""
Sender profile store — lightweight JSON-based longitudinal tracking.
Tracks tone distribution, PA/sarcasm frequency, score history per sender.
Stores at logs/sender_profiles.json.
"""

import json
import os
from datetime import datetime


PROFILE_PATH = "logs/sender_profiles.json"


class SenderProfile:

    def __init__(self):
        os.makedirs("logs", exist_ok=True)

    def _load(self) -> dict:
        """Load existing profiles from disk."""
        if not os.path.exists(PROFILE_PATH):
            return {}
        with open(PROFILE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)

    def _save(self, data: dict):
        """Write profiles to disk."""
        with open(PROFILE_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def update(self, sender_id: str, analysis: dict, score: int):
        """
        Update a sender's longitudinal profile.

        Args:
            sender_id: identifier string (name or email)
            analysis: dict of {task: {"label": str, "confidence": float}}
            score: professionalism score (0-100)
        """
        profiles = self._load()

        p = profiles.get(sender_id, {
            "email_count":        0,
            "avg_score":          0.0,
            "score_history":      [],
            "tone_distribution":  {},
            "pa_count":           0,
            "sarcasm_count":      0,
            "high_urgency_count": 0,
            "last_seen":          "",
        })

        p["email_count"] += 1
        p["score_history"].append(score)
        p["avg_score"] = round(
            sum(p["score_history"]) / len(p["score_history"]), 1
        )

        tone = analysis["tone"]["label"]
        p["tone_distribution"][tone] = p["tone_distribution"].get(tone, 0) + 1

        if analysis["passive_aggressive"]["label"] == "passive_aggressive":
            p["pa_count"] += 1

        if analysis["sarcasm"]["label"] == "sarcastic":
            p["sarcasm_count"] += 1

        if analysis["urgency"]["label"] == "high":
            p["high_urgency_count"] += 1

        p["last_seen"] = datetime.now().isoformat()

        profiles[sender_id] = p
        self._save(profiles)

    def get(self, sender_id: str) -> dict:
        """
        Retrieve a sender's profile.

        Args:
            sender_id: identifier string

        Returns:
            Profile dict or None if not found.
        """
        return self._load().get(sender_id)
