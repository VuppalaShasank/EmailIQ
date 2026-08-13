"""
Thread drift analysis — analyses a sequence of emails in a conversation
and reports tone drift direction (improving / stable / deteriorating).
"""


class ThreadAnalyzer:

    def __init__(self, emailiq):
        """
        Args:
            emailiq: an initialized EmailIQ orchestrator instance
        """
        self.emailiq = emailiq

    def analyze_thread(self, emails: list) -> dict:
        """
        Analyze a list of emails as a conversation thread.

        Args:
            emails: list of email text strings in chronological order

        Returns:
            dict with thread-level insights
        """
        results = []

        for i, email_text in enumerate(emails):
            result = self.emailiq.analyze_only(email_text)
            results.append({
                "index": i + 1,
                "score": result["professionalism_score"],
                "band": result["score_band"],
                "tone": result["analysis"]["tone"]["label"],
                "politeness": result["analysis"]["politeness"]["label"],
                "sarcasm": result["analysis"]["sarcasm"]["label"],
                "pa": result["analysis"]["passive_aggressive"]["label"],
                "urgency": result["analysis"]["urgency"]["label"],
                "risk_flags": result.get("risk_flags", []),
            })

        scores = [r["score"] for r in results]
        avg_score = round(sum(scores) / len(scores), 1)

        # Drift detection: compare first and last email scores
        drift_threshold = 15
        score_diff = scores[-1] - scores[0]

        if score_diff >= drift_threshold:
            drift = "Improving"
        elif score_diff <= -drift_threshold:
            drift = "Deteriorating"
        else:
            drift = "Stable"

        # Find most problematic email
        worst_idx = scores.index(min(scores))

        # Tone distribution across thread
        tone_dist = {}
        for r in results:
            tone_dist[r["tone"]] = tone_dist.get(r["tone"], 0) + 1

        return {
            "email_count": len(emails),
            "per_email": results,
            "avg_score": avg_score,
            "score_trend": scores,
            "drift": drift,
            "score_diff": score_diff,
            "worst_email_index": worst_idx + 1,
            "worst_email_score": scores[worst_idx],
            "tone_distribution": tone_dist,
        }
