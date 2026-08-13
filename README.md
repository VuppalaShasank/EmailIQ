# EmailIQ

EmailIQ is an AI-powered email intelligence platform that analyzes workplace emails across 7 communication dimensions, applies a multi-dimensional hybrid rule engine, computes a professionalism score, detects organizational risk flags, and rewrites problematic emails.

## Features
- **7-Dimension Analysis:** Classifies Politeness, Tone, Intent, Passive Aggression, Sarcasm, Urgency, and Power Dynamics using 7 independent fine-tuned RoBERTa models.
- **Hybrid Rule Engine:** Overrides AI model predictions with deterministic lexicons and regex patterns to ensure high precision on workplace-specific toxic phrases.
- **Professionalism Scoring:** Confidence-weighted deduction scoring (0-100) with organizational risk flag generation (e.g., "Hostile Workplace Communication", "Covert Passive-Aggression").
- **Thread Drift Analysis:** Analyzes a sequence of emails to detect if a conversation is improving or deteriorating.
- **AI Rewriting (4-Tier Fallback):** Rewrites toxic emails into professional ones, with a resilient fallback chain (Gemini 2.5 Flash -> Gemini 1.5 Flash -> Ollama Qwen -> Local Rule Rewriter).

## Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/VuppalaShasank/EmailIQ.git
   cd EmailIQ
   ```

2. **Set up Virtual Environment:**
   ```bash
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set your API Key:**
   Create a `.env` file in the root directory and add your Google Gemini API key:
   ```env
   GEMINI_API_KEY=your_api_key_here
   ```

*Note: The 7 fine-tuned RoBERTa models (`models/saved/`) are required for local inference but are excluded from version control due to size constraints. You must place your `.safetensors` model files in the `models/saved/` directory before running.*

## Running the Application

To run the Streamlit dashboard:

```bash
streamlit run app.py
```

This will open a 4-tab dashboard in your browser:
1. **Email Analysis:** Paste a single email to see its score, risk flags, and the 7-dimension breakdown.
2. **Email Rewriter:** View the side-by-side comparison of the original email versus the AI-improved version.
3. **Model Dashboard:** View the accuracy and F1 performance metrics of the 7 underlying RoBERTa models.
4. **Thread Drift:** Paste multiple emails from a thread to see a time-series graph of communication health.

## Project Structure
- `app.py`: The Streamlit frontend.
- `src/pipeline/`: Core inference engine orchestrating models, rules, and APIs.
- `rules/`: Hybrid rule engine lexicons and regex patterns.
- `models/saved/`: Directory intended for the 7 fine-tuned RoBERTa-base models.
- `configs/`: JSON configuration files for models and the application.
