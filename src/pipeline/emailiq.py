from src.pipeline.email_analyzer import EmailAnalyzer
from src.pipeline.email_rewriter import EmailRewriter
from src.pipeline.score_engine import compute_score
from src.pipeline.risk_engine import compute_risk_flags
from src.pipeline.subject_generator import SubjectGenerator
from src.pipeline.logger import AnalysisLogger
from src.pipeline.sender_profile import SenderProfile


class EmailIQ:

    def __init__(self):

        self.analyzer      = EmailAnalyzer()
        self.rewriter      = EmailRewriter()
        self.subject_gen   = SubjectGenerator()
        self.logger        = AnalysisLogger()
        self.profile_store = SenderProfile()

    def process(self, email_text: str, sender_id: str = None) -> dict:

        # Stage 1: Analysis (7 classifiers + PA hybrid override)
        analysis = self.analyzer.predict(
            email_text
        )

        # Stage 2: Professionalism score (confidence-weighted deduction)
        score, band = compute_score(analysis)

        # Stage 3: Risk flags (6 cross-signal rules)
        risk_flags = compute_risk_flags(analysis)

        # Stage 4: Rewrite (Gemini, context-aware)
        rewritten_email = self.rewriter.rewrite(
            email_text,
            analysis
        )

        # Stage 5: Subject line (Gemini, intent/urgency-matched)
        subject_line = self.subject_gen.generate(
            email_text,
            analysis
        )

        # Stage 6: Logging (CSV)
        self.logger.log(
            email_text, analysis, score, band, risk_flags, subject_line
        )

        # Stage 7: Sender profile (JSON, optional)
        if sender_id:
            self.profile_store.update(sender_id, analysis, score)

        return {
            "analysis":              analysis,
            "professionalism_score": score,
            "score_band":            band,
            "risk_flags":            risk_flags,
            "rewritten_email":       rewritten_email,
            "subject_line":          subject_line,
        }

    def analyze_only(self, email_text: str) -> dict:
        """
        Lightweight analysis — runs classifiers + score + risk flags only.
        Skips rewriting, subject generation, logging. ~10x faster.
        Used by thread drift analysis.
        """
        analysis = self.analyzer.predict(email_text)
        score, band = compute_score(analysis)
        risk_flags = compute_risk_flags(analysis)

        return {
            "analysis":              analysis,
            "professionalism_score": score,
            "score_band":            band,
            "risk_flags":            risk_flags,
        }