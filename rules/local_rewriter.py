"""
Local rule-based email rewriter — offline fallback.
Used when Gemini API quota is exhausted.
Applies pattern-based transformations to clean up problematic language.
"""

import re


# ---------------------------------------------------------------------------
# Phrase replacement map: problematic phrase -> professional alternative
# ---------------------------------------------------------------------------

PHRASE_REPLACEMENTS = {
    # Sarcastic / mocking
    "perhaps deadlines mean different things to different people":
        "I understand priorities may vary, but I would appreciate an update on the timeline.",
    "maybe deadlines mean different things":
        "I would appreciate clarity on the expected timeline.",
    "maybe i should stop assuming that deadlines matter":
        "I want to ensure we are aligned on the expected deadlines.",
    "stop assuming that deadlines matter":
        "ensure we are aligned on the expected deadlines",
    "glad someone remembered":
        "thank you for following up",
    "wasn't sure this would ever":
        "I appreciate you getting back to me",
    "whenever it becomes important enough":
        "when you have a moment",
    "mean different things to different people":
        "can vary, so I'd like to align on expectations",
    "not everyone understands":
        "it may be helpful to clarify",

    # Passive-aggressive
    "i have already asked three times":
        "I wanted to follow up on my previous requests",
    "asked three times":
        "followed up multiple times",
    "still waiting for":
        "following up on",
    "i am still waiting":
        "I wanted to follow up",
    "it is disappointing that":
        "I noticed that",
    "it's disappointing":
        "I noticed",
    "despite multiple reminders":
        "following my previous messages",
    "i have not received any update":
        "I have not yet received an update",
    "would have arrived by now":
        "was expected by now",
    "isn't a priority":
        "may need to be prioritized",
    "finally responding":
        "getting back to me",
    "ever be acknowledged":
        "be addressed",
    "as per my last email":
        "as mentioned previously",
    "per my last email":
        "as I mentioned",
    "as i mentioned before":
        "as previously discussed",
    "i thought i made it clear":
        "to clarify",
    "since you haven't responded":
        "I haven't heard back yet, so",
    "i'll take that as a no":
        "please let me know your decision",
    "whenever you get a chance":
        "when you have a moment",
    "no worries":
        "I understand",
    "just a friendly reminder":
        "a quick reminder",

    # Aggressive / frustrated
    "this is unacceptable":
        "this needs to be addressed",
    "i need this done now":
        "I would appreciate this being completed as soon as possible",
    "do it immediately":
        "please prioritize this",
    "you failed to":
        "it appears that",
    "you didn't bother":
        "it seems this was missed",
    "what part of this don't you understand":
        "let me clarify this further",
    "how many times do i have to":
        "I'd like to follow up once more on",
    "this is the last time":
        "I'd appreciate a resolution on",
}

# ---------------------------------------------------------------------------
# Greeting / closing templates
# ---------------------------------------------------------------------------

GREETINGS = {
    "upward":   "Dear {name},\n\n",
    "downward": "Hi {name},\n\n",
    "peer":     "Hi {name},\n\n",
}

CLOSINGS = {
    "upward":   "\n\nThank you for your time and guidance.\nBest regards",
    "downward": "\n\nPlease let me know if you have any questions.\nBest regards",
    "peer":     "\n\nLooking forward to your response.\nBest regards",
}


# ---------------------------------------------------------------------------
# Main local rewrite function
# ---------------------------------------------------------------------------

def local_rewrite(email_text: str, analysis: dict) -> str:
    """
    Rule-based email rewriter. Applies phrase replacements and
    structural improvements based on the analysis labels.
    """
    rewritten = email_text

    # Step 1: Apply phrase replacements (case-insensitive)
    for bad_phrase, good_phrase in PHRASE_REPLACEMENTS.items():
        pattern = re.compile(re.escape(bad_phrase), re.IGNORECASE)
        rewritten = pattern.sub(good_phrase, rewritten)

    # Step 2: Clean up lines
    lines = rewritten.split("\n")
    cleaned_lines = []
    for line in lines:
        stripped = line.strip()
        # Skip empty subject lines or header artifacts
        if stripped.lower().startswith("subject:"):
            continue
        cleaned_lines.append(line)
    rewritten = "\n".join(cleaned_lines).strip()

    # Step 3: Remove excessive punctuation (!!!, ???, etc.)
    rewritten = re.sub(r'!{2,}', '.', rewritten)
    rewritten = re.sub(r'\?{2,}', '?', rewritten)
    rewritten = re.sub(r'\.{3,}', '.', rewritten)

    # Step 4: Capitalize first letter of each sentence
    def capitalize_sentences(text):
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return ' '.join(s[0].upper() + s[1:] if s else s for s in sentences)

    rewritten = capitalize_sentences(rewritten)

    # Step 5: Add appropriate closing based on power dynamic
    power = analysis.get("power_dynamic", {}).get("label", "peer")
    closing = CLOSINGS.get(power, CLOSINGS["peer"])

    # Only add closing if not already present
    lower_text = rewritten.lower()
    has_closing = any(c in lower_text for c in [
        "best regards", "sincerely", "thank you", "thanks",
        "regards", "best wishes", "looking forward"
    ])
    if not has_closing:
        rewritten = rewritten.rstrip() + closing

    return rewritten
