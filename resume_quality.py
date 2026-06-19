"""
resume_quality.py
Analyzes the structural quality of a resume:
  - Section detection (education, experience, skills, etc.)
  - Length and word count analysis
  - Action verb usage scoring
  - Formatting quality checks
  - Overall resume quality score
"""

import re


# ──────────────────────────────────────────────
# Standard resume sections to look for
# ──────────────────────────────────────────────
RESUME_SECTIONS = {
    "Contact Info": [
        r"email", r"phone", r"linkedin", r"github", r"portfolio",
        r"address", r"contact", r"@\w+\.\w+", r"\+?\d[\d\s\-()]{7,}",
    ],
    "Summary / Objective": [
        r"summary", r"objective", r"profile", r"about me", r"career goal",
        r"professional summary", r"career objective",
    ],
    "Experience": [
        r"experience", r"work history", r"employment", r"professional experience",
        r"work experience", r"career history",
    ],
    "Education": [
        r"education", r"academic", r"qualification", r"degree",
        r"university", r"college", r"school",
    ],
    "Skills": [
        r"skills", r"technical skills", r"core competencies", r"technologies",
        r"tools", r"proficiencies", r"expertise",
    ],
    "Projects": [
        r"projects", r"personal projects", r"key projects", r"portfolio",
    ],
    "Certifications": [
        r"certification", r"certificate", r"license", r"credential",
        r"accreditation",
    ],
    "Achievements / Awards": [
        r"achievement", r"award", r"honor", r"recognition", r"accomplishment",
    ],
    "Languages": [
        r"languages", r"language proficiency",
    ],
    "Volunteer / Extracurricular": [
        r"volunteer", r"extracurricular", r"community", r"activities",
    ],
}

# ──────────────────────────────────────────────
# Strong action verbs for resume bullet points
# ──────────────────────────────────────────────
STRONG_ACTION_VERBS = [
    "achieved", "accelerated", "accomplished", "administered", "advanced",
    "analyzed", "architected", "automated", "built", "championed",
    "collaborated", "conceptualized", "consolidated", "created", "delivered",
    "designed", "developed", "directed", "drove", "eliminated",
    "engineered", "established", "exceeded", "executed", "expanded",
    "facilitated", "generated", "headed", "identified", "implemented",
    "improved", "increased", "influenced", "initiated", "innovated",
    "integrated", "introduced", "launched", "led", "leveraged",
    "managed", "maximized", "mentored", "migrated", "modernized",
    "negotiated", "optimized", "orchestrated", "oversaw", "pioneered",
    "planned", "produced", "proposed", "re-architected", "reduced",
    "refactored", "reorganized", "resolved", "revamped", "scaled",
    "spearheaded", "streamlined", "strengthened", "supervised", "surpassed",
    "transformed", "unified", "upgraded",
]

WEAK_PHRASES = [
    "responsible for", "duties included", "tasked with", "helped with",
    "assisted in", "was involved in", "worked on", "participated in",
    "in charge of", "handled",
]


def analyze_resume_quality(resume_text: str) -> dict:
    """
    Perform a comprehensive quality analysis on the resume text.

    Returns:
        A dict with:
          - quality_score: int (0-100)
          - sections_found: list of detected sections
          - sections_missing: list of important sections not found
          - word_count: total words
          - action_verbs_found: list of strong action verbs used
          - weak_phrases_found: list of weak phrases detected
          - suggestions: list of improvement tips
          - checks: dict of pass/fail quality checks
    """
    text_lower = resume_text.lower()
    words = resume_text.split()
    word_count = len(words)
    lines = resume_text.strip().split("\n")
    line_count = len([l for l in lines if l.strip()])

    # ── 1. Section Detection ──
    sections_found = []
    sections_missing = []

    for section_name, patterns in RESUME_SECTIONS.items():
        found = any(re.search(p, text_lower) for p in patterns)
        if found:
            sections_found.append(section_name)
        else:
            sections_missing.append(section_name)

    # ── 2. Action Verb Analysis ──
    action_verbs_found = []
    for verb in STRONG_ACTION_VERBS:
        if re.search(r"\b" + verb + r"\b", text_lower):
            action_verbs_found.append(verb)

    weak_phrases_found = []
    for phrase in WEAK_PHRASES:
        if phrase in text_lower:
            weak_phrases_found.append(phrase)

    # ── 3. Quality Checks ──
    checks = {
        "Has Contact Info": "Contact Info" in sections_found,
        "Has Experience Section": "Experience" in sections_found,
        "Has Education Section": "Education" in sections_found,
        "Has Skills Section": "Skills" in sections_found,
        "Good Length (200+ words)": word_count >= 200,
        "Not Too Long (<1200 words)": word_count <= 1200,
        "Uses Action Verbs (5+)": len(action_verbs_found) >= 5,
        "No Weak Phrases": len(weak_phrases_found) == 0,
        "Has Summary/Objective": "Summary / Objective" in sections_found,
    }

    # ── 4. Generate Suggestions ──
    suggestions = []

    if "Contact Info" not in sections_found:
        suggestions.append("Add your email, phone number, and LinkedIn/GitHub at the top.")

    if "Summary / Objective" not in sections_found:
        suggestions.append("Add a professional summary or objective statement at the top.")

    if "Experience" not in sections_found:
        suggestions.append("Add a work experience section with company names, roles, and dates.")

    if "Education" not in sections_found:
        suggestions.append("Add an education section with your degree(s) and institution(s).")

    if "Skills" not in sections_found:
        suggestions.append("Add a dedicated skills section listing your technical and soft skills.")

    if "Projects" not in sections_found:
        suggestions.append("Consider adding a projects section to showcase hands-on work.")

    if word_count < 200:
        suggestions.append(f"Your resume is very short ({word_count} words). Add more detail to your experience and projects.")

    if word_count > 1200:
        suggestions.append(f"Your resume is quite long ({word_count} words). Consider trimming to 1-2 pages.")

    if len(action_verbs_found) < 5:
        suggestions.append(
            "Use more strong action verbs (e.g., 'Developed', 'Led', 'Optimized') "
            "instead of passive language."
        )

    if weak_phrases_found:
        suggestions.append(
            f"Replace weak phrases like '{weak_phrases_found[0]}' with action-oriented language. "
            f"Found {len(weak_phrases_found)} weak phrase(s)."
        )

    if "Certifications" not in sections_found:
        suggestions.append("Add certifications if you have any (AWS, Google, Coursera, etc.).")

    # ── 5. Calculate Quality Score ──
    score = 0

    # Sections (up to 40 points)
    important_sections = ["Contact Info", "Experience", "Education", "Skills"]
    for s in important_sections:
        if s in sections_found:
            score += 8  # 32 points max for important sections

    optional_sections = ["Summary / Objective", "Projects", "Certifications"]
    for s in optional_sections:
        if s in sections_found:
            score += 4  # 12 points max for optional sections

    # But cap at 44
    section_score = min(score, 44)

    # Length quality (up to 15 points)
    if 300 <= word_count <= 800:
        length_score = 15
    elif 200 <= word_count <= 1200:
        length_score = 10
    else:
        length_score = 3

    # Action verbs (up to 20 points)
    verb_count = len(action_verbs_found)
    if verb_count >= 15:
        verb_score = 20
    elif verb_count >= 10:
        verb_score = 16
    elif verb_count >= 5:
        verb_score = 12
    elif verb_count >= 2:
        verb_score = 6
    else:
        verb_score = 0

    # Weak phrases penalty (up to -10 points)
    weak_penalty = min(len(weak_phrases_found) * 3, 10)

    # Formatting (up to 10 points)
    format_score = 0
    if line_count > 20:
        format_score += 5  # Has decent structure
    if any(re.search(r"\d{4}", resume_text) for _ in [1]):
        format_score += 3  # Has years (dates)
    if re.search(r"[•\-\*]\s", resume_text):
        format_score += 2  # Uses bullet points

    quality_score = section_score + length_score + verb_score + format_score - weak_penalty
    quality_score = max(0, min(100, quality_score))  # Clamp 0-100

    return {
        "quality_score": quality_score,
        "sections_found": sections_found,
        "sections_missing": sections_missing,
        "word_count": word_count,
        "line_count": line_count,
        "action_verbs_found": action_verbs_found,
        "weak_phrases_found": weak_phrases_found,
        "suggestions": suggestions,
        "checks": checks,
    }


def analyze_keyword_density(resume_text: str, job_description: str) -> dict:
    """
    Compare keyword usage between resume and job description.

    Returns:
        A dict with:
          - jd_keywords: top keywords from job description
          - found_in_resume: JD keywords present in resume
          - missing_from_resume: JD keywords absent from resume
          - density_score: percentage of JD keywords found in resume
    """
    # Extract meaningful keywords from JD (words 4+ chars, excluding common words)
    stop_words = {
        "about", "above", "after", "again", "against", "all", "also", "am", "an",
        "and", "any", "are", "aren", "arent", "as", "at", "be", "because", "been",
        "before", "being", "below", "between", "both", "but", "by", "can", "could",
        "couldn", "couldnt", "did", "didn", "didnt", "do", "does", "doesn", "doesnt",
        "doing", "don", "dont", "down", "during", "each", "few", "for", "from",
        "further", "get", "had", "hadn", "hadnt", "has", "hasn", "hasnt", "have",
        "haven", "havent", "having", "he", "her", "here", "hers", "herself", "him",
        "himself", "his", "how", "if", "in", "into", "is", "isn", "isnt", "it",
        "its", "itself", "just", "let", "like", "may", "me", "might", "more",
        "most", "must", "mustn", "mustnt", "my", "myself", "need", "no", "nor",
        "not", "now", "of", "off", "on", "once", "only", "or", "other", "our",
        "ours", "ourselves", "out", "over", "own", "per", "same", "shan", "shant",
        "she", "should", "shouldn", "shouldnt", "so", "some", "such", "than",
        "that", "the", "their", "theirs", "them", "themselves", "then", "there",
        "these", "they", "this", "those", "through", "to", "too", "under", "until",
        "up", "upon", "us", "very", "was", "wasn", "wasnt", "we", "were", "weren",
        "werent", "what", "when", "where", "which", "while", "who", "whom", "why",
        "will", "with", "won", "wont", "would", "wouldn", "wouldnt", "you", "your",
        "yours", "yourself", "yourselves", "able", "etc", "including", "within",
        "without", "along", "across", "around", "based", "using", "used", "use",
        "well", "work", "working", "role", "team", "company", "join", "looking",
        "required", "requirements", "qualifications", "preferred", "plus", "years",
        "year", "strong", "experience", "knowledge", "ability",
    }

    jd_words = re.findall(r"\b[a-z]{4,}\b", job_description.lower())
    resume_lower = resume_text.lower()

    # Count keyword frequency in JD
    keyword_freq = {}
    for word in jd_words:
        if word not in stop_words:
            keyword_freq[word] = keyword_freq.get(word, 0) + 1

    # Get top keywords (sorted by frequency)
    top_keywords = sorted(keyword_freq.items(), key=lambda x: x[1], reverse=True)[:30]
    top_kw_list = [kw for kw, freq in top_keywords]

    found_in_resume = []
    missing_from_resume = []

    for kw in top_kw_list:
        if re.search(r"\b" + re.escape(kw) + r"\b", resume_lower):
            found_in_resume.append(kw)
        else:
            missing_from_resume.append(kw)

    density_score = round((len(found_in_resume) / len(top_kw_list)) * 100, 1) if top_kw_list else 0

    return {
        "jd_keywords": top_kw_list,
        "found_in_resume": found_in_resume,
        "missing_from_resume": missing_from_resume,
        "density_score": density_score,
        "keyword_details": {kw: freq for kw, freq in top_keywords},
    }
