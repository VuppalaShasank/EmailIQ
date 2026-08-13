import os

import pandas as pd
import google.generativeai as genai
from dotenv import load_dotenv

from rules.rewrite_rules import REWRITE_CONSTRAINTS, POWER_GUIDANCE, URGENCY_GUIDANCE

load_dotenv()

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

REWRITE_CSV = "data/raw/data/rewrite_dataset.csv"


class EmailRewriter:

    def __init__(self):

        self.model = genai.GenerativeModel(
            "gemini-2.5-flash"
        )

    def rewrite(
        self,
        email_text,
        analysis
    ):

        # Extract labels from analysis
        politeness = analysis["politeness"]["label"]
        tone       = analysis["tone"]["label"]
        sarcasm    = analysis["sarcasm"]["label"]
        pa         = analysis["passive_aggressive"]["label"]
        intent     = analysis["intent"]["label"]
        urgency    = analysis["urgency"]["label"]
        power      = analysis["power_dynamic"]["label"]

        # Build detected issues list
        issues = []
        if politeness == "impolite":
            issues.append("- Politeness: impolite")
        if tone in ("aggressive", "frustrated"):
            issues.append(f"- Tone: {tone}")
        if sarcasm == "sarcastic":
            issues.append("- Sarcasm detected")
        if pa == "passive_aggressive":
            issues.append("- Passive-aggressive language detected")
        if urgency == "high":
            issues.append("- Urgency: high")

        issues_text = "\n".join(issues) if issues else "- No major issues detected"

        # Build constraints from canonical rules
        constraints  = "\n".join(f"- {c}" for c in REWRITE_CONSTRAINTS)
        power_note   = POWER_GUIDANCE.get(power, POWER_GUIDANCE["peer"])
        urgency_note = URGENCY_GUIDANCE.get(urgency, URGENCY_GUIDANCE["low"])

        # Pull 2 few-shot examples from rewrite_dataset.csv
        few_shot = ""
        try:
            sample = pd.read_csv(REWRITE_CSV).dropna().sample(2, random_state=42)
            examples = []
            for _, row in sample.iterrows():
                src = str(row["source"])[:300]
                tgt = str(row["target"])[:300]
                examples.append(f"Original:\n{src}\n\nImproved:\n{tgt}")
            few_shot = "\n\n---\n\n".join(examples)
            few_shot = f"\nExamples of good rewrites:\n\n{few_shot}\n\n---\n"
        except Exception:
            few_shot = ""

        prompt = f"""You are a professional email improvement assistant.

Detected Issues:
{issues_text}

Context:
- Power Dynamic: {power} — {power_note}
- Urgency: {urgency} — {urgency_note}
- Intent: {intent}

Rewriting Constraints:
{constraints}
{few_shot}
Original Email:
{email_text}

Rewrite the email following all constraints above.
Return only the rewritten email body."""

        try:
            # Tier 1: Gemini 2.5 Flash (primary)
            response = self.model.generate_content(prompt)
            return response.text.strip()

        except Exception as e:
            # Tier 2: Gemini 1.5 Flash (separate quota bucket)
            try:
                fallback_model = genai.GenerativeModel("gemini-1.5-flash")
                response = fallback_model.generate_content(prompt)
                return response.text.strip()
            except Exception as fallback_e:
                print(f"\nGemini Error (Primary): {e}")
                print(f"Gemini Error (Fallback): {fallback_e}")

                # Tier 3: Qwen 2.5 via Ollama (local, no API limits)
                try:
                    import requests
                    print("Trying Qwen 2.5 via Ollama...")
                    resp = requests.post(
                        "http://localhost:11434/api/generate",
                        json={
                            "model": "qwen2.5:3b",
                            "prompt": prompt,
                            "stream": False
                        },
                        timeout=60
                    )
                    if resp.status_code == 200:
                        return resp.json()["response"].strip()
                    else:
                        raise Exception(f"Ollama returned {resp.status_code}")
                except Exception as ollama_e:
                    print(f"Ollama Error: {ollama_e}")

                    # Tier 4: Local rule-based rewriter (always works)
                    print("Using local rule-based rewriter...\n")
                    from rules.local_rewriter import local_rewrite
                    return local_rewrite(email_text, analysis)