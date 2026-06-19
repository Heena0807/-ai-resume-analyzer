"""
skill_matcher.py
Extracts skills from text and calculates the ATS match score between
a resume and a job description.
"""

import re
from skills_database import ALL_SKILLS


def extract_skills(text: str) -> set:
    """
    Scan text and return the set of known skills found in it.

    Uses word-boundary regex so 'java' won't accidentally match inside
    'javascript' (order: longer skills checked first to handle overlaps).

    Args:
        text: Raw text from resume or job description.

    Returns:
        A set of lowercase skill names found in the text.
    """
    text_lower = text.lower()
    found_skills = set()

    # Sort skills longest-first so "spring boot" is matched before "spring"
    # and "react native" before "react"
    sorted_skills = sorted(ALL_SKILLS, key=len, reverse=True)

    for skill in sorted_skills:
        # Use word-boundary match; escape special chars like +, #, .
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, text_lower):
            found_skills.add(skill)

    return found_skills


def calculate_ats_score(resume_skills: set, job_skills: set) -> dict:
    """
    Compare resume skills against job description skills.

    ATS Score = (matched skills / total job skills) * 100

    Args:
        resume_skills: Set of skills extracted from the resume.
        job_skills: Set of skills extracted from the job description.

    Returns:
        A dict with:
          - score: float (0-100)
          - matched_skills: list of skills in both resume and job description
          - missing_skills: list of skills in job description but not in resume
          - extra_skills: list of skills in resume but not in job description
          - total_job_skills: count of skills required by the job
    """
    if not job_skills:
        return {
            "score": 0.0,
            "matched_skills": [],
            "missing_skills": [],
            "extra_skills": list(resume_skills),
            "total_job_skills": 0,
        }

    matched = resume_skills & job_skills        # intersection
    missing = job_skills - resume_skills         # in job but not resume
    extra = resume_skills - job_skills           # in resume but not job

    score = (len(matched) / len(job_skills)) * 100

    return {
        "score": round(score, 1),
        "matched_skills": sorted(matched),
        "missing_skills": sorted(missing),
        "extra_skills": sorted(extra),
        "total_job_skills": len(job_skills),
    }
