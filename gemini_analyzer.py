"""
gemini_analyzer.py
AI analysis engine with dual API support:
  - PRIMARY: Groq API (Llama 3.3 70B) — fast, free, generous limits
  - FALLBACK: Google Gemini API — used if Groq fails
Generates: resume feedback, improvement suggestions, interview questions,
learning roadmap, and cover letters.
"""

import google.generativeai as genai
from groq import Groq
from groq import APIError as GroqAPIError


# ──────────────────────────────────────────────
# API Configuration
# ──────────────────────────────────────────────
_groq_client = None
_gemini_configured = False

GEMINI_FALLBACK_MODELS = [
    "gemini-2.0-flash",
    "gemini-1.5-flash",
    "gemini-1.5-flash-latest",
]

GROQ_MODELS = [
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
    "mixtral-8x7b-32768",
]


def configure_apis(gemini_key: str = "", groq_key: str = ""):
    """Configure available API clients."""
    global _groq_client, _gemini_configured

    if groq_key:
        try:
            _groq_client = Groq(api_key=groq_key)
        except Exception:
            _groq_client = None

    if gemini_key:
        try:
            genai.configure(api_key=gemini_key)
            _gemini_configured = True
        except Exception:
            _gemini_configured = False


def _call_groq(prompt: str) -> str:
    """Try Groq API with model fallback."""
    if not _groq_client:
        raise RuntimeError("Groq client not configured")

    for model_name in GROQ_MODELS:
        try:
            response = _groq_client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": "system", "content": "You are an expert career coach and technical recruiter."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.7,
                max_tokens=4000,
            )
            return response.choices[0].message.content
        except Exception:
            continue

    raise RuntimeError("All Groq models failed")


def _call_gemini(prompt: str) -> str:
    """Try Gemini API with model fallback."""
    if not _gemini_configured:
        raise RuntimeError("Gemini not configured")

    for model_name in GEMINI_FALLBACK_MODELS:
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt)
            return response.text
        except Exception:
            continue

    raise RuntimeError("All Gemini models failed")


def _call_ai(prompt: str) -> str:
    """
    Call AI with automatic fallback: Groq first, then Gemini.
    """
    # Try Groq first (faster, more generous free tier)
    try:
        return _call_groq(prompt)
    except Exception:
        pass

    # Fallback to Gemini
    try:
        return _call_gemini(prompt)
    except Exception:
        pass

    raise RuntimeError(
        "Both Groq and Gemini APIs are currently unavailable.\n\n"
        "Possible reasons:\n"
        "- Rate limits reached (wait 1 minute and try again)\n"
        "- API keys not configured correctly\n\n"
        "Get a free Groq key at: https://console.groq.com/keys\n"
        "Get a free Gemini key at: https://aistudio.google.com/apikey"
    )


# ──────────────────────────────────────────────
# Public Functions
# ──────────────────────────────────────────────

# Keep old function names for backward compatibility
def configure_gemini(api_key: str):
    """Legacy function — configures Gemini. Use configure_apis() instead."""
    global _gemini_configured
    if api_key:
        try:
            genai.configure(api_key=api_key)
            _gemini_configured = True
        except Exception:
            pass


def analyze_resume(
    resume_text: str,
    job_description: str,
    matched_skills: list,
    missing_skills: list,
    ats_score: float,
) -> dict:
    """
    Send resume data and job description to AI and get structured analysis.

    Returns:
        A dict with keys: feedback, improvements, interview_questions, learning_roadmap
    """
    max_chars = 6000
    resume_snippet = resume_text[:max_chars]
    job_snippet = job_description[:max_chars]

    prompt = f"""You are an expert career coach and technical recruiter.
Analyze the following resume against the job description and provide structured output.

--- RESUME ---
{resume_snippet}

--- JOB DESCRIPTION ---
{job_snippet}

--- ATS ANALYSIS ---
ATS Score: {ats_score}%
Matched Skills: {', '.join(matched_skills) if matched_skills else 'None'}
Missing Skills: {', '.join(missing_skills) if missing_skills else 'None'}

Please provide your response in exactly these 4 sections. Use the section headers as written:

### Resume Feedback
Provide honest, constructive feedback on how well this resume aligns with the job description. Comment on the overall impression, strengths, and gaps. Keep it to 3-5 bullet points.

### Improvement Suggestions
Give 4-6 specific, actionable suggestions to improve this resume for the target role. Include advice on keywords to add, sections to enhance, and formatting tips.

### Interview Questions
List 6-8 likely interview questions the candidate may face for this role, mixing technical and behavioral questions.

### Learning Roadmap
Create a step-by-step learning roadmap for the missing skills. For each missing skill, suggest:
- What to learn
- Recommended resources (free courses, documentation, projects)
- Estimated time to gain basic proficiency
Present this as a numbered list prioritized by importance to the role.
"""

    raw_text = _call_ai(prompt)
    return _parse_sections(raw_text)


def generate_cover_letter(
    resume_text: str,
    job_description: str,
    matched_skills: list,
) -> str:
    """Generate a tailored cover letter using AI."""
    max_chars = 5000
    resume_snippet = resume_text[:max_chars]
    job_snippet = job_description[:max_chars]

    prompt = f"""You are a professional cover letter writer.
Write a compelling, personalized cover letter based on the following resume and job description.
Keep it professional, concise (3-4 paragraphs), and highlight the candidate's strongest qualifications.

--- RESUME ---
{resume_snippet}

--- JOB DESCRIPTION ---
{job_snippet}

--- MATCHED SKILLS ---
{', '.join(matched_skills) if matched_skills else 'None identified'}

Write the cover letter directly. Use [Your Name], [Date], [Company Name], [Hiring Manager] as placeholders where needed. Do not include any headers or explanations outside the letter itself.
"""

    return _call_ai(prompt)


# ──────────────────────────────────────────────
# Internal Helpers
# ──────────────────────────────────────────────

def _parse_sections(text: str) -> dict:
    """Split AI markdown response into 4 sections."""
    sections = {
        "feedback": "",
        "improvements": "",
        "interview_questions": "",
        "learning_roadmap": "",
    }

    markers = [
        ("### Resume Feedback", "feedback"),
        ("### Improvement Suggestions", "improvements"),
        ("### Interview Questions", "interview_questions"),
        ("### Learning Roadmap", "learning_roadmap"),
    ]

    positions = []
    for header, key in markers:
        idx = text.find(header)
        if idx != -1:
            positions.append((idx, idx + len(header), key))

    positions.sort(key=lambda x: x[0])

    for i, (start, header_end, key) in enumerate(positions):
        if i + 1 < len(positions):
            next_start = positions[i + 1][0]
            sections[key] = text[header_end:next_start].strip()
        else:
            sections[key] = text[header_end:].strip()

    if all(v == "" for v in sections.values()):
        sections["feedback"] = text

    return sections
