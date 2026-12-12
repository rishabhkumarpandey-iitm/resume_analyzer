"""Streamlit dashboard for comparing resumes with job descriptions."""

import html
import os

import streamlit as st

from utils.analyzer import ResumeAnalysis, analyze_resume
from utils.parser import extract_text_from_pdf

st.set_page_config(page_title="AI Resume & JD Analyzer", page_icon="📄", layout="wide")

st.title("AI Resume & Job Description Analyzer")
st.write(
    "Compare a resume with a job description to identify fit, relevant skills, "
    "and targeted improvements."
)

with st.sidebar:
    st.header("How to use")
    st.markdown(
        "1. Upload a text-based PDF resume.\n"
        "2. Paste the complete job description.\n"
        "3. Select **Analyze resume** to review the results."
    )
    if not os.getenv("GEMINI_API_KEY"):
        api_key_override = st.text_input(
            "Gemini API key",
            type="password",
            help="Used for this app session only. Configure GEMINI_API_KEY in .env to avoid entering it here.",
        )
        if api_key_override:
            os.environ["GEMINI_API_KEY"] = api_key_override

resume_col, jd_col = st.columns(2)
with resume_col:
    resume_file = st.file_uploader("Upload your resume (PDF)", type=["pdf"])
with jd_col:
    jd_text = st.text_area(
        "Job description",
        height=250,
        placeholder="Paste the job description here...",
    )

if st.button("Analyze resume", type="primary"):
    if resume_file is None or not jd_text.strip():
        st.error("Please upload a PDF resume and provide a job description.")
    else:
        try:
            resume_text = extract_text_from_pdf(resume_file.getvalue())
        except ValueError as exc:
            st.error(str(exc))
        else:
            try:
                with st.spinner("Analyzing your resume against the job description..."):
                    analysis: ResumeAnalysis = analyze_resume(resume_text, jd_text.strip())
            except RuntimeError as exc:
                st.error(str(exc))
            else:
                st.subheader("Analysis results")
                score_col, summary_col = st.columns([1, 3])
                with score_col:
                    st.metric("Match score", f"{analysis.match_score}%")
                    st.progress(analysis.match_score / 100)
                with summary_col:
                    st.markdown("#### Executive summary")
                    st.write(analysis.summary)

                matched_col, missing_col = st.columns(2)
                with matched_col:
                    st.markdown("#### Matched skills")
                    if analysis.matched_skills:
                        matched_badges = " ".join(
                            f'<span style="display:inline-block;background:#e6f4ea;color:#176b35;'
                            f'padding:4px 10px;border-radius:16px;margin:3px;">'
                            f"{html.escape(skill)}</span>"
                            for skill in analysis.matched_skills
                        )
                        st.markdown(matched_badges, unsafe_allow_html=True)
                    else:
                        st.caption("No overlapping skills were identified.")
                with missing_col:
                    st.markdown("#### Missing keywords")
                    if analysis.missing_keywords:
                        missing_badges = " ".join(
                            f'<span style="display:inline-block;background:#fff0e6;color:#9a3412;'
                            f'padding:4px 10px;border-radius:16px;margin:3px;">'
                            f"{html.escape(keyword)}</span>"
                            for keyword in analysis.missing_keywords
                        )
                        st.markdown(missing_badges, unsafe_allow_html=True)
                    else:
                        st.caption("No critical missing keywords were identified.")

                st.markdown("#### Key strengths")
                for strength in analysis.strengths:
                    st.markdown(f"- {strength}")

                st.markdown("#### Resume bullet improvements")
                for index, improvement in enumerate(analysis.bullet_improvements, start=1):
                    with st.expander(f"Suggested improvement {index}"):
                        before_col, after_col = st.columns(2)
                        with before_col:
                            st.markdown("**Before**")
                            st.write(improvement["original"])
                        with after_col:
                            st.markdown("**After**")
                            st.write(improvement["improved"])
                        st.markdown("**Why this is stronger**")
                        st.write(improvement["reason"])
