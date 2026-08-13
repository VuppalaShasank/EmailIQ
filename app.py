import sys
import os

# Ensure project root is on path so src/ and rules/ are importable
# regardless of whether the app is run from root or app/ subdirectory
_PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import streamlit as st
import pandas as pd
import json

from src.pipeline.emailiq import EmailIQ


st.set_page_config(
    page_title="EmailIQ",
    page_icon="📧",
    layout="wide"
)


@st.cache_resource
def load_emailiq():
    return EmailIQ()


def get_label(item):
    if isinstance(item, dict):
        return item.get("label", "")
    return str(item)


def get_confidence(item):
    if isinstance(item, dict):
        return float(item.get("confidence", 0.0))
    return 0.0


# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------

if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None

if "input_email" not in st.session_state:
    st.session_state.input_email = ""

if "history" not in st.session_state:
    st.session_state.history = []

st.title("📧 EmailIQ")
st.subheader("AI-Powered Email Intelligence Assistant")

tab1, tab2, tab3, tab4 = st.tabs(
    ["📊 Email Analysis", "✍️ Email Rewriter", "📈 Model Dashboard", "🧵 Thread Drift"]
)

# ---------------------------------------------------------------------------
# TAB 1: ANALYSIS
# ---------------------------------------------------------------------------
with tab1:
    st.header("Email Analysis")

    sender_name = st.text_input(
        "Sender Name (optional — for profile tracking)",
        placeholder="e.g. John Smith"
    )

    email_text = st.text_area(
        "Enter Email",
        value=st.session_state.input_email,
        height=250,
        placeholder="Paste the email you want to analyze here..."
    )

    col1, col2 = st.columns(2)

    with col1:
        analyze_button = st.button("Analyze & Rewrite", use_container_width=True)

    with col2:
        clear_button = st.button("Clear", use_container_width=True)

    if clear_button:
        st.session_state.analysis_result = None
        st.session_state.input_email = ""
        st.rerun()

    if analyze_button:
        if not email_text.strip():
            st.warning("Please enter an email first.")
        else:
            st.session_state.input_email = email_text

            progress = st.progress(0, text="Starting...")

            progress.progress(15, text="Loading models...")
            with st.spinner("Analyzing email..."):
                emailiq = load_emailiq()

                progress.progress(50, text="Running analysis...")

                sender_id = sender_name.strip() if sender_name.strip() else None
                result = emailiq.process(email_text, sender_id=sender_id)

                progress.progress(100, text="Done!")

            st.session_state.analysis_result = result
            st.success("Analysis completed successfully.")

            st.session_state.history.insert(
                0,
                {
                    "email": email_text[:120] + ("..." if len(email_text) > 120 else ""),
                    "score": result["professionalism_score"],
                    "band": result["score_band"],
                }
            )
            st.session_state.history = st.session_state.history[:5]

    if st.session_state.analysis_result:
        result = st.session_state.analysis_result
        analysis = result["analysis"]
        score = result["professionalism_score"]
        band = result["score_band"]
        risk_flags = result["risk_flags"]

        st.subheader("Analysis Results")

        # -----------------------------------------------------------
        # Professionalism Score + Band
        # -----------------------------------------------------------
        m1, m2 = st.columns(2)
        with m1:
            st.metric("Professionalism Score", f"{score}/100")
        with m2:
            band_colors = {
                "Excellent": "🟢",
                "Acceptable": "🔵",
                "Needs Improvement": "🟠",
                "Poor": "🔴",
            }
            st.metric("Score Band", f"{band_colors.get(band, '')} {band}")

        # -----------------------------------------------------------
        # Risk Flags
        # -----------------------------------------------------------
        if risk_flags:
            st.subheader("⚠️ Risk Flags")
            badge_colors = {"HIGH": "🔴", "MEDIUM": "🟠", "LOW": "🟡"}
            for flag in risk_flags:
                st.write(
                    f"{badge_colors.get(flag['level'], '⚪')} "
                    f"**{flag['level']}** — {flag['flag']}"
                )

        # -----------------------------------------------------------
        # 7 Classifier Results
        # -----------------------------------------------------------
        c1, c2, c3, c4 = st.columns(4)

        with c1:
            st.markdown("**Politeness**")
            st.write(f"{get_label(analysis['politeness']).title()}  ({get_confidence(analysis['politeness'])}%)")
            st.progress(get_confidence(analysis["politeness"]) / 100)

            st.markdown("**Tone**")
            st.write(f"{get_label(analysis['tone']).title()}  ({get_confidence(analysis['tone'])}%)")
            st.progress(get_confidence(analysis["tone"]) / 100)

        with c2:
            st.markdown("**Sarcasm**")
            st.write(f"{get_label(analysis['sarcasm']).title()}  ({get_confidence(analysis['sarcasm'])}%)")
            st.progress(get_confidence(analysis["sarcasm"]) / 100)

            st.markdown("**Intent**")
            st.write(f"{get_label(analysis['intent']).title()}  ({get_confidence(analysis['intent'])}%)")
            st.progress(get_confidence(analysis["intent"]) / 100)

        with c3:
            st.markdown("**Urgency**")
            st.write(f"{get_label(analysis['urgency']).title()}  ({get_confidence(analysis['urgency'])}%)")
            st.progress(get_confidence(analysis["urgency"]) / 100)

            st.markdown("**Power Dynamic**")
            st.write(f"{get_label(analysis['power_dynamic']).title()}  ({get_confidence(analysis['power_dynamic'])}%)")
            st.progress(get_confidence(analysis["power_dynamic"]) / 100)

        with c4:
            st.markdown("**Passive Aggressive**")
            st.write(f"{get_label(analysis['passive_aggressive']).title()}  ({get_confidence(analysis['passive_aggressive'])}%)")
            st.progress(get_confidence(analysis["passive_aggressive"]) / 100)

            pa_source = analysis["passive_aggressive"].get("source", "model")
            if pa_source == "rule_override":
                st.caption("🔧 _Detected by rule engine override_")

        # -----------------------------------------------------------
        # Download report
        # -----------------------------------------------------------
        risk_text = "\n".join(
            [f"- [{f['level']}] {f['flag']}" for f in risk_flags]
        ) if risk_flags else "- None"

        report_text = f"""EmailIQ Analysis Report

Original Email:
{st.session_state.input_email}

Analysis:
- Politeness: {get_label(analysis['politeness'])} ({get_confidence(analysis['politeness'])}%)
- Tone: {get_label(analysis['tone'])} ({get_confidence(analysis['tone'])}%)
- Sarcasm: {get_label(analysis['sarcasm'])} ({get_confidence(analysis['sarcasm'])}%)
- Passive Aggressive: {get_label(analysis['passive_aggressive'])} ({get_confidence(analysis['passive_aggressive'])}%)
- Intent: {get_label(analysis['intent'])} ({get_confidence(analysis['intent'])}%)
- Urgency: {get_label(analysis['urgency'])} ({get_confidence(analysis['urgency'])}%)
- Power Dynamic: {get_label(analysis['power_dynamic'])} ({get_confidence(analysis['power_dynamic'])}%)

Professionalism Score: {score}/100 ({band})

Risk Flags:
{risk_text}

Subject Line:
{result['subject_line']}

Rewritten Email:
{result['rewritten_email']}
"""

        st.download_button(
            "Download Analysis Report",
            data=report_text,
            file_name="emailiq_report.txt",
            mime="text/plain"
        )
    else:
        st.info("Run an analysis to see the model predictions here.")

# ---------------------------------------------------------------------------
# TAB 2: REWRITE
# ---------------------------------------------------------------------------
with tab2:
    st.header("Email Rewriter")

    if st.session_state.analysis_result:
        result = st.session_state.analysis_result
        original_email = st.session_state.input_email
        rewritten_email = result["rewritten_email"]
        subject_line = result["subject_line"]

        # Subject line display
        st.subheader("📌 Generated Subject Line")
        st.info(subject_line)

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Original Email")
            st.text_area(
                "Original Email",
                value=original_email,
                height=280,
                disabled=True,
                label_visibility="collapsed"
            )

        with col2:
            st.subheader("AI Improved Email")
            st.text_area(
                "AI Improved Email",
                value=rewritten_email,
                height=280,
                disabled=True,
                label_visibility="collapsed"
            )

        # Risk flags in rewriter tab
        risk_flags = result["risk_flags"]
        if risk_flags:
            st.subheader("Issues Addressed")
            badge_colors = {"HIGH": "🔴", "MEDIUM": "🟠", "LOW": "🟡"}
            for flag in risk_flags:
                st.write(
                    f"{badge_colors.get(flag['level'], '⚪')} "
                    f"**{flag['level']}** — {flag['flag']}"
                )
        else:
            st.success("No significant issues detected — email is already professional.")

        st.download_button(
            "Download Rewritten Email",
            data=rewritten_email,
            file_name="rewritten_email.txt",
            mime="text/plain"
        )
    else:
        st.info("Analyze an email first to see the rewritten version here.")

# ---------------------------------------------------------------------------
# TAB 3: DASHBOARD
# ---------------------------------------------------------------------------
with tab3:
    st.header("Model Dashboard")

    st.subheader("Model Performance")

    performance_df = pd.DataFrame(
        {
            "Model": [
                "Politeness",
                "Tone",
                "Sarcasm",
                "Passive Aggressive",
                "Intent",
                "Urgency",
                "Power Dynamic"
            ],
            "Accuracy": [
                96.40,
                86.37,
                93.32,
                98.80,
                99.58,
                97.50,
                99.10
            ],
            "F1 Score": [
                96.36,
                85.81,
                93.25,
                98.58,
                99.58,
                96.75,
                98.65
            ]
        }
    )

    st.bar_chart(
        performance_df.set_index("Model")
    )

    st.table(performance_df)

    st.subheader("Project Summary")

    d1, d2, d3, d4 = st.columns(4)
    d1.metric("Total Models", "7")
    d2.metric("Base Model", "RoBERTa")
    d3.metric("Generative AI", "Gemini Flash")
    d4.metric("Status", "Ready")

    st.info(
        "This project analyzes email tone, intent, politeness, sarcasm, urgency, "
        "passive aggression, and power dynamic, then rewrites the email professionally."
    )

    if st.session_state.history:
        st.subheader("Recent Analyses")
        for item in st.session_state.history:
            st.write(
                f"• {item['email']} — "
                f"Score: **{item['score']}/100** ({item['band']})"
            )

# ---------------------------------------------------------------------------
# TAB 4: THREAD DRIFT
# ---------------------------------------------------------------------------
with tab4:
    st.header("Thread Drift Analysis")
    st.markdown(
        "Paste a conversation thread to analyze how tone and professionalism "
        "change over time. **Separate each email with `---` (oldest first).**"
    )

    thread_text = st.text_area(
        "Email Thread",
        height=300,
        placeholder="Hi, could you send the report?\n---\nStill waiting on that report.\n---\nSend it NOW."
    )

    if st.button("Analyze Thread", use_container_width=True):
        if not thread_text.strip():
            st.warning("Please enter at least one email.")
        else:
            emails = [e.strip() for e in thread_text.split("---") if e.strip()]
            if len(emails) < 2:
                st.warning("Please enter at least two emails separated by `---`.")
            else:
                with st.spinner(f"Analyzing {len(emails)} emails..."):
                    emailiq = load_emailiq()
                    from src.pipeline.thread_analyzer import ThreadAnalyzer
                    analyzer = ThreadAnalyzer(emailiq)
                    res = analyzer.analyze_thread(emails)

                st.success("Thread analysis complete!")

                # -------------------------------------------------------
                # Summary Metrics Row
                # -------------------------------------------------------
                drift_icon = {"Improving": "🟢", "Stable": "🟡", "Deteriorating": "🔴"}
                drift_delta = res["score_diff"]
                delta_str = f"{drift_delta:+d} pts" if drift_delta != 0 else "0"

                m1, m2, m3, m4 = st.columns(4)
                with m1:
                    st.metric("Total Emails", res["email_count"])
                with m2:
                    st.metric("Avg Score", f"{res['avg_score']}/100")
                with m3:
                    st.metric(
                        "Thread Drift",
                        f"{drift_icon.get(res['drift'], '⚪')} {res['drift']}",
                        delta=delta_str,
                        delta_color="normal" if drift_delta >= 0 else "inverse"
                    )
                with m4:
                    total_flags = sum(len(e["risk_flags"]) for e in res["per_email"])
                    st.metric("Total Risk Flags", total_flags)

                st.divider()

                # -------------------------------------------------------
                # Score Trend Chart
                # -------------------------------------------------------
                st.subheader("Score Trend")

                trend_df = pd.DataFrame({
                    "Email #": [f"Email {r['index']}" for r in res["per_email"]],
                    "Professionalism Score": res["score_trend"]
                }).set_index("Email #")

                st.line_chart(trend_df)

                # -------------------------------------------------------
                # Per-Email Breakdown Table
                # -------------------------------------------------------
                st.subheader("Per-Email Breakdown")

                band_emoji = {
                    "Excellent": "🟢",
                    "Acceptable": "🔵",
                    "Needs Improvement": "🟠",
                    "Poor": "🔴"
                }

                table_data = []
                for r in res["per_email"]:
                    table_data.append({
                        "Email #": r["index"],
                        "Score": r["score"],
                        "Band": f"{band_emoji.get(r['band'], '')} {r['band']}",
                        "Tone": r["tone"].title(),
                        "Politeness": r["politeness"].title(),
                        "Sarcasm": r["sarcasm"].title(),
                        "Passive Aggr.": r["pa"].replace("_", " ").title(),
                        "Urgency": r["urgency"].title(),
                        "Flags": len(r["risk_flags"]),
                    })

                st.dataframe(
                    pd.DataFrame(table_data),
                    use_container_width=True,
                    hide_index=True
                )

                # -------------------------------------------------------
                # Tone Distribution
                # -------------------------------------------------------
                col_a, col_b = st.columns(2)

                with col_a:
                    st.subheader("Tone Distribution")
                    tone_dist = res["tone_distribution"]
                    if tone_dist:
                        tone_df = pd.DataFrame(
                            list(tone_dist.items()),
                            columns=["Tone", "Count"]
                        ).set_index("Tone")
                        st.bar_chart(tone_df)

                with col_b:
                    st.subheader("Dimension Flags")
                    # Count how many emails had issues per dimension
                    dim_counts = {
                        "Sarcastic": sum(1 for r in res["per_email"] if r["sarcasm"] == "sarcastic"),
                        "Passive-Aggressive": sum(1 for r in res["per_email"] if r["pa"] == "passive_aggressive"),
                        "Frustrated/Aggressive": sum(1 for r in res["per_email"] if r["tone"] in ["frustrated", "aggressive"]),
                        "High Urgency": sum(1 for r in res["per_email"] if r["urgency"] == "high"),
                        "Impolite": sum(1 for r in res["per_email"] if r["politeness"] == "impolite"),
                    }
                    for dim, count in dim_counts.items():
                        if count > 0:
                            st.warning(f"**{dim}** detected in {count}/{res['email_count']} emails")
                    if all(c == 0 for c in dim_counts.values()):
                        st.success("No communication issues detected across the thread.")

                st.divider()

                # -------------------------------------------------------
                # Risk Flag Timeline
                # -------------------------------------------------------
                flagged_emails = [r for r in res["per_email"] if r["risk_flags"]]
                if flagged_emails:
                    st.subheader("Risk Flag Timeline")
                    badge_colors = {"HIGH": "🔴", "MEDIUM": "🟠", "LOW": "🟡"}
                    for r in flagged_emails:
                        for flag in r["risk_flags"]:
                            st.write(
                                f"**Email {r['index']}** — "
                                f"{badge_colors.get(flag['level'], '⚪')} "
                                f"**{flag['level']}** — {flag['flag']}"
                            )

                # -------------------------------------------------------
                # Worst Email Highlight
                # -------------------------------------------------------
                st.subheader("Worst Email in Thread")
                worst = res["per_email"][res["worst_email_index"] - 1]
                st.error(
                    f"**Email {worst['index']}** scored **{worst['score']}/100** "
                    f"({worst['band']}) — Tone: {worst['tone'].title()}, "
                    f"Sarcasm: {worst['sarcasm'].title()}, "
                    f"PA: {worst['pa'].replace('_', ' ').title()}"
                )
                st.text(emails[res["worst_email_index"] - 1])

                # -------------------------------------------------------
                # Expandable Per-Email Details
                # -------------------------------------------------------
                st.subheader("Detailed Per-Email Analysis")
                for i, r in enumerate(res["per_email"]):
                    with st.expander(
                        f"Email {r['index']} — Score: {r['score']}/100 "
                        f"({r['band']})"
                    ):
                        st.text(emails[i])
                        st.markdown("---")
                        dc1, dc2, dc3, dc4 = st.columns(4)
                        with dc1:
                            st.markdown(f"**Politeness:** {r['politeness'].title()}")
                            st.markdown(f"**Tone:** {r['tone'].title()}")
                        with dc2:
                            st.markdown(f"**Sarcasm:** {r['sarcasm'].title()}")
                            st.markdown(f"**PA:** {r['pa'].replace('_', ' ').title()}")
                        with dc3:
                            st.markdown(f"**Urgency:** {r['urgency'].title()}")
                        with dc4:
                            if r["risk_flags"]:
                                for flag in r["risk_flags"]:
                                    st.markdown(
                                        f"⚠️ **{flag['level']}** — {flag['flag']}"
                                    )
                            else:
                                st.markdown("✅ No risk flags")

                # -------------------------------------------------------
                # Thread Health Summary
                # -------------------------------------------------------
                st.divider()
                st.subheader("Thread Health Summary")
                if res["drift"] == "Deteriorating":
                    st.error(
                        "⚠️ **This conversation is deteriorating.** "
                        f"The professionalism score dropped by {abs(drift_delta)} points "
                        "from the first to the last email. Consider de-escalating."
                    )
                elif res["drift"] == "Improving":
                    st.success(
                        "✅ **This conversation is improving.** "
                        f"The professionalism score increased by {drift_delta} points. "
                        "Communication is trending in a positive direction."
                    )
                else:
                    if res["avg_score"] >= 85:
                        st.success(
                            "✅ **This conversation is stable and professional.** "
                            f"Average score: {res['avg_score']}/100."
                        )
                    else:
                        st.warning(
                            "⚠️ **This conversation is stable but has room for improvement.** "
                            f"Average score: {res['avg_score']}/100."
                        )
