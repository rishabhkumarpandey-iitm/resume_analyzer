"""Gemini-powered resume analysis with validated structured output."""

import os
from typing import Any

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, ConfigDict, Field, field_validator

load_dotenv()


class ResumeAnalysis(BaseModel):
    """Structured evaluation of a resume against a job description."""

    model_config = ConfigDict(extra="forbid", strict=True)

    match_score: int = Field(ge=0, le=100)
    summary: str = Field(description="A two-sentence executive summary of candidate fit.")
    matched_skills: list[str] = Field(
        description="Skills or keywords present in both the resume and job description."
    )
    missing_keywords: list[str] = Field(
        description="Critical skills or tools from the job description missing in the resume."
    )
    strengths: list[str] = Field(min_length=3, max_length=3)
    bullet_improvements: list[dict[str, str]] = Field(min_length=3, max_length=3)

    @field_validator("bullet_improvements")
    @classmethod
    def validate_bullet_improvements(
        cls, improvements: list[dict[str, str]]
    ) -> list[dict[str, str]]:
        required_keys = {"original", "improved", "reason"}
        if any(set(improvement) != required_keys for improvement in improvements):
            raise ValueError(
                "Each bullet improvement must contain only original, improved, and reason."
            )
        return improvements


def analyze_resume(resume_text: str, jd_text: str) -> ResumeAnalysis:
    """Analyze a resume against a job description using Gemini structured output."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_api_key_here":
        raise RuntimeError(
            "GEMINI_API_KEY is missing. Set it in your .env file or the app sidebar."
        )

    prompt = f"""
Analyze the candidate's resume against the job description below.
Return a two-sentence executive summary, exactly three relevant strengths, and
exactly three resume bullet improvements. Rewrite weak bullets using the STAR
method, stay faithful to evidence in the resume, and align improvements with
the job description. Do not invent achievements, skills, or metrics. Identify
matched skills and critical missing job keywords accurately.

RESUME:
{resume_text}

JOB DESCRIPTION:
{jd_text}
"""

    try:
        client = genai.Client()
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=ResumeAnalysis,
                temperature=0.2,
            ),
        )
        if isinstance(response.parsed, ResumeAnalysis):
            return response.parsed
        if response.parsed is not None:
            return ResumeAnalysis.model_validate(response.parsed)
        if response.text:
            return ResumeAnalysis.model_validate_json(response.text)
        raise RuntimeError("Gemini returned an empty analysis response.")
    except Exception as exc:
        if isinstance(exc, RuntimeError) and str(exc).startswith("Gemini returned"):
            raise
        raise RuntimeError(f"Gemini analysis failed: {exc}") from exc
