"""
Subject line generator using Gemini API.
Uses the same API key and model as the email rewriter — no extra dependency.
"""

import os

import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)


class SubjectGenerator:

    def __init__(self):

        self.model = genai.GenerativeModel(
            "gemini-2.5-flash"
        )

    def generate(self, email_text: str, analysis: dict) -> str:
        """
        Generate a concise, professional subject line.

        Args:
            email_text: raw email body
            analysis: dict of {task: {"label": str, "confidence": float}}

        Returns:
            Subject line string (max ~10 words)
        """
        intent  = analysis["intent"]["label"]
        urgency = analysis["urgency"]["label"]
        tone    = analysis["tone"]["label"]
        power   = analysis["power_dynamic"]["label"]
        snippet = email_text[:300]

        prompt = f"""You are an email subject line generator.

Email context:
- Intent: {intent}
- Urgency: {urgency}
- Tone: {tone}
- Power dynamic: {power}

Email snippet (first 300 chars):
{snippet}

Generate one concise, professional subject line (maximum 10 words).
Return only the subject line. No quotes. No explanation."""

        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception:
            urgency_label = urgency.title()
            return f"[{intent.replace('-', ' ').title()}] — {urgency_label} Priority"
