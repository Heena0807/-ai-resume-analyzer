"""
skill_extractor.py
NLP-based skill extraction using spaCy tokenization and EntityRuler pattern matching.
Identifies technical skills from resume and job description text using:
  - spaCy tokenization and lemmatization
  - EntityRuler with custom skill patterns
  - Phrase matching for multi-word skills
"""

import spacy
from spacy.pipeline import EntityRuler
from spacy.matcher import PhraseMatcher
from skills_database import (
    PROGRAMMING_LANGUAGES,
    WEB_TECHNOLOGIES,
    BACKEND_FRAMEWORKS,
    MOBILE_TECHNOLOGIES,
    DATABASES,
    CLOUD_AND_DEVOPS,
    DATA_SCIENCE_AND_ML,
    TOOLS_AND_PLATFORMS,
    CYBERSECURITY,
    ARCHITECTURE_AND_CONCEPTS,
    SOFT_SKILLS,
    ALL_SKILLS,
)

# ──────────────────────────────────────────────
# Load spaCy model (cached after first load)
# ──────────────────────────────────────────────
_nlp = None
_matcher = None


def _get_nlp():
    """Load and cache the spaCy model with EntityRuler for skill detection."""
    global _nlp
    if _nlp is not None:
        return _nlp

    _nlp = spacy.load("en_core_web_sm")

    # Add EntityRuler with skill patterns
    ruler = _nlp.add_pipe("entity_ruler", before="ner", config={"overwrite_ents": True})

    patterns = []
    for skill in ALL_SKILLS:
        patterns.append({
            "label": "SKILL",
            "pattern": skill,
        })

    ruler.add_patterns(patterns)
    return _nlp


def _get_matcher(nlp):
    """Create a PhraseMatcher for efficient multi-word skill matching."""
    global _matcher
    if _matcher is not None:
        return _matcher

    _matcher = PhraseMatcher(nlp.vocab, attr="LOWER")

    # Sort skills longest-first for better multi-word matching
    sorted_skills = sorted(ALL_SKILLS, key=len, reverse=True)
    patterns = [nlp.make_doc(skill) for skill in sorted_skills]
    _matcher.add("SKILLS", patterns)

    return _matcher


# ──────────────────────────────────────────────
# Public Functions
# ──────────────────────────────────────────────

def extract_skills_nlp(text: str) -> set:
    """
    Extract technical and soft skills from text using spaCy NLP.

    Uses a combination of:
      1. EntityRuler — pattern-based skill detection in the NLP pipeline
      2. PhraseMatcher — efficient phrase matching for multi-word skills
      3. Token lemmatization — catches variations (e.g., "developing" -> "develop")

    Args:
        text: Raw text from resume or job description.

    Returns:
        A set of lowercase skill names found in the text.
    """
    nlp = _get_nlp()
    matcher = _get_matcher(nlp)

    found_skills = set()
    text_lower = text.lower()

    # ── Method 1: EntityRuler (built into the pipeline) ──
    doc = nlp(text)
    for ent in doc.ents:
        if ent.label_ == "SKILL":
            found_skills.add(ent.text.lower())

    # ── Method 2: PhraseMatcher (catches multi-word skills) ──
    matches = matcher(doc)
    for match_id, start, end in matches:
        span = doc[start:end]
        found_skills.add(span.text.lower())

    # ── Method 3: Lemmatized token matching ──
    # Catches variations like "programming" matching "python" context
    for token in doc:
        lemma = token.lemma_.lower()
        if lemma in ALL_SKILLS:
            found_skills.add(lemma)

    # ── Method 4: Direct lowercase scan (fallback for edge cases) ──
    # Sort longest-first to handle "spring boot" before "spring"
    for skill in sorted(ALL_SKILLS, key=len, reverse=True):
        if skill in text_lower:
            found_skills.add(skill)

    return found_skills


def calculate_ats_score_nlp(resume_skills: set, job_skills: set) -> dict:
    """
    Compare resume skills against job description skills.

    ATS Score = (matched skills / total job skills) × 100

    Args:
        resume_skills: Set of skills extracted from the resume.
        job_skills: Set of skills extracted from the job description.

    Returns:
        A dict with:
          - score: float (0-100)
          - matched_skills: list of skills in both resume and job description
          - missing_skills: list of skills in job description but not in resume
          - additional_skills: list of skills in resume but not in job description
          - total_job_skills: count of skills required by the job
    """
    if not job_skills:
        return {
            "score": 0.0,
            "matched_skills": [],
            "missing_skills": [],
            "additional_skills": sorted(resume_skills),
            "total_job_skills": 0,
        }

    matched = resume_skills & job_skills
    missing = job_skills - resume_skills
    additional = resume_skills - job_skills

    score = (len(matched) / len(job_skills)) * 100

    return {
        "score": round(score, 1),
        "matched_skills": sorted(matched),
        "missing_skills": sorted(missing),
        "additional_skills": sorted(additional),
        "total_job_skills": len(job_skills),
    }


def get_skill_categories(skills: set) -> dict:
    """
    Categorize a set of skills into predefined categories.

    Args:
        skills: A set of skill names.

    Returns:
        A dict mapping category names to lists of found skills.
    """
    categories = {
        "Programming Languages": [],
        "Web Technologies": [],
        "Frameworks": [],
        "Mobile": [],
        "Databases": [],
        "Cloud & DevOps": [],
        "Data Science & ML": [],
        "Tools & Platforms": [],
        "Cybersecurity": [],
        "Architecture & Concepts": [],
        "Soft Skills": [],
    }

    category_map = {
        "Programming Languages": PROGRAMMING_LANGUAGES,
        "Web Technologies": WEB_TECHNOLOGIES,
        "Frameworks": BACKEND_FRAMEWORKS,
        "Mobile": MOBILE_TECHNOLOGIES,
        "Databases": DATABASES,
        "Cloud & DevOps": CLOUD_AND_DEVOPS,
        "Data Science & ML": DATA_SCIENCE_AND_ML,
        "Tools & Platforms": TOOLS_AND_PLATFORMS,
        "Cybersecurity": CYBERSECURITY,
        "Architecture & Concepts": ARCHITECTURE_AND_CONCEPTS,
        "Soft Skills": SOFT_SKILLS,
    }

    for cat_name, cat_skills in category_map.items():
        for skill in cat_skills:
            if skill in skills:
                categories[cat_name].append(skill)

    # Sort each category and remove empty ones
    return {k: sorted(v) for k, v in categories.items() if v}
