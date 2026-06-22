"""
app.py
Main Streamlit application for the AI Resume Analyzer.
Entry point: run with `streamlit run app.py`
"""

import os
import streamlit as st
from dotenv import load_dotenv

from pdf_extractor import extract_text_from_pdf
from skill_extractor import extract_skills_nlp, calculate_ats_score_nlp, get_skill_categories
from gemini_analyzer import configure_apis, analyze_resume
from resume_quality import analyze_resume_quality, analyze_keyword_density

# ──────────────────────────────────────────────
# Load API keys from .env file
# ──────────────────────────────────────────────
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

# ──────────────────────────────────────────────
# Page configuration
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ──────────────────────────────────────────────
# Custom CSS
# ──────────────────────────────────────────────
st.markdown("""
<style>
    /* ══════════════════════════════════════
       COLOR PALETTE — Metallic Chic Blues
       #3D52A0  #7091E6  #8697C4  #EDE8F5  #ADBBDA
       ══════════════════════════════════════ */

    /* ── Global Background ── */
    .stApp {
        background: linear-gradient(135deg, #1a2340 0%, #3D52A0 50%, #2a3a6e 100%) !important;
    }
    #MainMenu, header, footer { visibility: hidden !important; }

    /* ── ALL text: light lavender on dark bg ── */
    html, body,
    .stApp,
    .main .block-container,
    [data-testid="stVerticalBlock"],
    [data-testid="stVerticalBlockBorderWrapper"],
    .stMarkdown, .stText, .stCaption,
    [data-testid="stMarkdownContainer"],
    [data-testid="stMarkdownContainer"] > *,
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] h1,
    [data-testid="stMarkdownContainer"] h2,
    [data-testid="stMarkdownContainer"] h3,
    [data-testid="stMarkdownContainer"] h4,
    [data-testid="stMarkdownContainer"] h5,
    [data-testid="stMarkdownContainer"] h6,
    [data-testid="stMarkdownContainer"] li,
    [data-testid="stMarkdownContainer"] span,
    [data-testid="stMarkdownContainer"] strong,
    [data-testid="stMarkdownContainer"] em,
    [data-testid="stMarkdownContainer"] a,
    [data-testid="stMarkdownContainer"] code,
    [data-testid="stMarkdownContainer"] blockquote,
    h1, h2, h3, h4, h5, h6,
    p, li, span, label, strong, em, small,
    div[class*="emotion-cache"],
    div[data-testid*="st"]  {
        color: #EDE8F5 !important;
    }

    /* Captions — softer periwinkle */
    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] p,
    .stCaption, small {
        color: #ADBBDA !important;
    }

    /* ── Tabs ── */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px !important;
        background: transparent !important;
    }
    .stTabs [data-baseweb="tab"] {
        color: #ADBBDA !important;
        font-size: 1rem !important;
        font-weight: 600 !important;
        background: rgba(61, 82, 160, 0.4) !important;
        border-radius: 10px !important;
        padding: 10px 20px !important;
        border: 1px solid rgba(134, 151, 196, 0.3) !important;
    }
    .stTabs [aria-selected="true"] {
        color: #ffffff !important;
        background: linear-gradient(135deg, #7091E6, #3D52A0) !important;
        border-color: #7091E6 !important;
    }
    .stTabs [data-baseweb="tab-highlight"] { background: transparent !important; }
    .stTabs [data-baseweb="tab-border"] { display: none !important; }

    /* ── Metrics ── */
    [data-testid="stMetric"] {
        background: rgba(61, 82, 160, 0.3) !important;
        border-radius: 12px !important;
        padding: 12px !important;
        border: 1px solid rgba(134, 151, 196, 0.2) !important;
    }
    [data-testid="stMetricLabel"] { color: #ADBBDA !important; }
    [data-testid="stMetricValue"] { color: #EDE8F5 !important; }

    /* ── Alerts (success/info/warning/error) ── */
    [data-testid="stAlert"] {
        border-radius: 10px !important;
        background: rgba(61, 82, 160, 0.25) !important;
        border: 1px solid rgba(134, 151, 196, 0.2) !important;
    }
    [data-testid="stAlert"] p,
    [data-testid="stAlert"] li,
    [data-testid="stAlert"] span,
    [data-testid="stAlert"] div,
    [data-baseweb="notification"] p,
    [data-baseweb="notification"] span {
        color: #EDE8F5 !important;
    }

    /* ── Expanders ── */
    .streamlit-expanderHeader {
        background: rgba(61, 82, 160, 0.35) !important;
        border: 1px solid rgba(134, 151, 196, 0.25) !important;
        border-radius: 12px !important;
        font-size: 1.05rem !important;
        font-weight: 600 !important;
        color: #EDE8F5 !important;
        padding: 12px 18px !important;
    }
    .streamlit-expanderHeader svg { fill: #EDE8F5 !important; }
    .streamlit-expanderContent {
        background: rgba(61, 82, 160, 0.15) !important;
        border: 1px solid rgba(134, 151, 196, 0.15) !important;
        border-top: none !important;
        border-radius: 0 0 12px 12px !important;
        padding: 18px !important;
    }
    .streamlit-expanderContent p,
    .streamlit-expanderContent li,
    .streamlit-expanderContent span {
        color: #EDE8F5 !important;
    }

    /* ── Buttons ── */
    .stButton > button {
        background: linear-gradient(135deg, #7091E6, #3D52A0) !important;
        color: #ffffff !important;
        font-size: 1.1rem !important;
        font-weight: 700 !important;
        padding: 14px 40px !important;
        border-radius: 12px !important;
        border: 1px solid #7091E6 !important;
        box-shadow: 0 5px 20px rgba(112, 145, 230, 0.35) !important;
    }
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 30px rgba(112, 145, 230, 0.55) !important;
        background: linear-gradient(135deg, #8697C4, #7091E6) !important;
    }
    .stDownloadButton > button {
        background: linear-gradient(135deg, #7091E6, #3D52A0) !important;
        color: #ffffff !important;
        font-weight: 600 !important;
        border-radius: 10px !important;
        border: 1px solid #7091E6 !important;
    }

    /* ── Text inputs / text areas ── */
    .stTextArea textarea,
    .stTextInput input {
        background: rgba(26, 35, 64, 0.85) !important;
        border: 1px solid #8697C4 !important;
        border-radius: 12px !important;
        color: #EDE8F5 !important;
        caret-color: #EDE8F5 !important;
    }
    .stTextArea textarea::placeholder,
    .stTextInput input::placeholder { color: #8697C4 !important; }
    .stTextArea label, .stTextInput label {
        color: #ADBBDA !important;
    }

    /* ── File uploader ── */
    [data-testid="stFileUploader"] {
        background: rgba(26, 35, 64, 0.6) !important;
        border: 2px dashed #8697C4 !important;
        border-radius: 15px !important;
    }
    [data-testid="stFileUploader"] label,
    [data-testid="stFileUploader"] span,
    [data-testid="stFileUploader"] p {
        color: #ADBBDA !important;
    }

    /* ── Progress bar ── */
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #7091E6, #3D52A0) !important;
        border-radius: 10px !important;
    }

    /* ── Spinner ── */
    .stSpinner > div { border-top-color: #7091E6 !important; }

    /* ── Divider ── */
    hr { border-color: rgba(134, 151, 196, 0.3) !important; }

    /* ══════════════════════════════════════
       CUSTOM COMPONENTS
       ══════════════════════════════════════ */

    .hero {
        text-align: center;
        padding: 40px 20px 30px 20px;
        background: linear-gradient(135deg, #3D52A0 0%, #7091E6 100%);
        border-radius: 20px;
        margin-bottom: 30px;
        box-shadow: 0 10px 40px rgba(61, 82, 160, 0.5);
        border: 1px solid rgba(134, 151, 196, 0.3);
    }
    .hero h1 { color: #ffffff !important; font-size: 2.8rem; font-weight: 800; margin: 0; }
    .hero p  { color: #EDE8F5 !important; font-size: 1.2rem; margin-top: 8px; }

    .section-header {
        font-size: 1.5rem; font-weight: 700;
        color: #7091E6 !important;
        margin-top: 25px; margin-bottom: 15px;
        padding-bottom: 8px;
        border-bottom: 2px solid #8697C4;
    }

    .score-container { display: flex; justify-content: center; padding: 25px; }
    .score-circle {
        width: 180px; height: 180px; border-radius: 50%;
        display: flex; flex-direction: column; justify-content: center; align-items: center;
        box-shadow: 0 0 40px rgba(112, 145, 230, 0.5);
    }
    .score-circle .score-value { font-size: 3.2rem; font-weight: 900; color: #ffffff !important; }
    .score-circle .score-label { font-size: 0.85rem; color: #EDE8F5 !important; text-transform: uppercase; letter-spacing: 2px; }
    .score-green  { background: conic-gradient(#7091E6 0%, #3D52A0 100%); }
    .score-orange { background: conic-gradient(#ADBBDA 0%, #8697C4 100%); }
    .score-red    { background: conic-gradient(#8697C4 0%, #3D52A0 100%); }

    .skill-badge-match { display: inline-block; background: linear-gradient(135deg, #7091E6, #3D52A0); color: #ffffff !important; padding: 6px 16px; border-radius: 25px; margin: 4px; font-size: 0.85rem; font-weight: 600; }
    .skill-badge-miss  { display: inline-block; background: linear-gradient(135deg, #8697C4, #3D52A0); color: #EDE8F5 !important; padding: 6px 16px; border-radius: 25px; margin: 4px; font-size: 0.85rem; font-weight: 600; border: 1px solid #8697C4; }
    .skill-badge-extra { display: inline-block; background: rgba(112, 145, 230, 0.3); color: #EDE8F5 !important; padding: 6px 16px; border-radius: 25px; margin: 4px; font-size: 0.85rem; font-weight: 600; border: 1px solid #7091E6; }
    .keyword-found { display: inline-block; background: rgba(112, 145, 230, 0.25); color: #7091E6 !important; padding: 4px 12px; border-radius: 20px; margin: 3px; font-size: 0.8rem; border: 1px solid #7091E6; font-weight: 600; }
    .keyword-miss  { display: inline-block; background: rgba(134, 151, 196, 0.2); color: #ADBBDA !important; padding: 4px 12px; border-radius: 20px; margin: 3px; font-size: 0.8rem; border: 1px solid #8697C4; font-weight: 600; }

    .stats-row { display: flex; gap: 12px; margin: 15px 0; flex-wrap: wrap; }
    .stat-card {
        flex: 1; min-width: 140px;
        background: rgba(61, 82, 160, 0.3);
        border: 1px solid rgba(134, 151, 196, 0.3);
        border-radius: 15px; padding: 18px; text-align: center;
    }
    .stat-card .stat-number { font-size: 2rem; font-weight: 800; color: #7091E6 !important; }
    .stat-card .stat-label  { font-size: 0.8rem; color: #ADBBDA !important; text-transform: uppercase; letter-spacing: 1px; margin-top: 4px; }

    .check-pass { display: block; color: #7091E6 !important; font-weight: 600; font-size: 1rem; padding: 5px 0; }
    .check-fail { display: block; color: #ADBBDA !important; font-weight: 600; font-size: 1rem; padding: 5px 0; }
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────
# Hero Section
# ──────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <h1>🎯 AI Resume Analyzer</h1>
    <p>Upload your resume &amp; job description — get ATS score, skill analysis, resume quality check, and AI-powered feedback</p>
</div>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────
# Input section
# ──────────────────────────────────────────────
st.markdown('<div class="section-header">📋 Upload Your Details</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    st.markdown("##### 📄 Resume (PDF)")
    uploaded_file = st.file_uploader(
        "Drop your resume here", type=["pdf"], label_visibility="collapsed"
    )
    if uploaded_file:
        st.success(f"✅ {uploaded_file.name} uploaded!")

with col2:
    st.markdown("##### 💼 Job Description")
    job_description = st.text_area(
        "Paste the job description",
        height=220,
        label_visibility="collapsed",
        placeholder="Paste the full job description here...\n\nInclude requirements, skills, qualifications for best results.",
    )

st.markdown("")
btn_col = st.columns([1, 2, 1])
with btn_col[1]:
    analyze_clicked = st.button("🚀  Analyze Resume", type="primary", use_container_width=True)


# ══════════════════════════════════════════════
# ANALYSIS
# ══════════════════════════════════════════════
if analyze_clicked:
    if not GEMINI_API_KEY and not GROQ_API_KEY:
        st.error("No API key found. Please create a `.env` file with `GROQ_API_KEY=your_key` (free at https://console.groq.com/keys)")
        st.stop()
    if not uploaded_file:
        st.warning("⬆️ Please upload your PDF resume above.")
        st.stop()
    if not job_description.strip():
        st.warning("⬆️ Please paste a job description above.")
        st.stop()

    # ── Extract PDF text ──
    with st.spinner("📖 Extracting text from resume..."):
        try:
            resume_text = extract_text_from_pdf(uploaded_file)
        except ValueError as e:
            st.error(str(e))
            st.stop()
        except Exception as e:
            st.error(f"Error reading PDF: {e}")
            st.stop()

    # ── Skills & ATS Score (spaCy NLP) ──
    with st.spinner("🧠 Analyzing skills with NLP..."):
        resume_skills = extract_skills_nlp(resume_text)
        job_skills = extract_skills_nlp(job_description)

    ats_result = calculate_ats_score_nlp(resume_skills, job_skills)
    ats_score = ats_result["score"]
    matched_skills = ats_result["matched_skills"]
    missing_skills = ats_result["missing_skills"]
    extra_skills = ats_result["additional_skills"]

    # ── Resume Quality Analysis ──
    with st.spinner("📊 Checking resume quality..."):
        quality_result = analyze_resume_quality(resume_text)

    # ── Keyword Density Analysis ──
    with st.spinner("🔑 Analyzing keyword density..."):
        keyword_result = analyze_keyword_density(resume_text, job_description)

    # ══════════════════════════════════════════
    # RESULTS: TABS for organized display
    # ══════════════════════════════════════════
    st.markdown("")
    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 ATS Score",
        "📝 Resume Quality",
        "🔑 Keyword Analysis",
        "🤖 AI Insights",
    ])

    # ──────────────────────────────────────────
    # TAB 1: ATS Score & Skills
    # ──────────────────────────────────────────
    with tab1:
        if ats_score >= 75:
            score_class, score_emoji, score_msg = "score-green", "🎉", "Excellent Match!"
        elif ats_score >= 50:
            score_class, score_emoji, score_msg = "score-orange", "👍", "Good Match — Room to Improve"
        else:
            score_class, score_emoji, score_msg = "score-red", "💪", "Needs Improvement"

        st.markdown(f"""
        <div class="score-container">
            <div class="score-circle {score_class}">
                <div class="score-value">{ats_score}%</div>
                <div class="score-label">ATS Score</div>
            </div>
        </div>
        <div style="text-align:center; margin-top:-10px;">
            <span style="font-size:1.2rem; color:#e0e0e0;">{score_emoji} {score_msg}</span>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class="stats-row">
            <div class="stat-card">
                <div class="stat-number" style="color:#10b981;">{len(matched_skills)}</div>
                <div class="stat-label">Matched</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" style="color:#ef4444;">{len(missing_skills)}</div>
                <div class="stat-label">Missing</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" style="color:#a78bfa;">{ats_result['total_job_skills']}</div>
                <div class="stat-label">Total Required</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" style="color:#6366f1;">{len(extra_skills)}</div>
                <div class="stat-label">Bonus Skills</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("#### ✅ Matched Skills")
        if matched_skills:
            badges = "".join(f'<span class="skill-badge-match">{s}</span>' for s in matched_skills)
            st.markdown(f'<div>{badges}</div>', unsafe_allow_html=True)
        else:
            st.info("No matching skills found.")

        st.markdown("#### ❌ Missing Skills")
        if missing_skills:
            badges = "".join(f'<span class="skill-badge-miss">{s}</span>' for s in missing_skills)
            st.markdown(f'<div>{badges}</div>', unsafe_allow_html=True)
        else:
            st.info("🎉 No missing skills — perfect match!")

        if extra_skills:
            st.markdown("#### 💡 Bonus Skills in Your Resume")
            badges = "".join(f'<span class="skill-badge-extra">{s}</span>' for s in extra_skills)
            st.markdown(f'<div>{badges}</div>', unsafe_allow_html=True)

        # ── Categorized Skills View ──
        st.markdown("")
        st.markdown("#### 📂 Skills by Category")
        resume_categories = get_skill_categories(resume_skills)
        if resume_categories:
            for cat_name, cat_skills in resume_categories.items():
                badges = "".join(f'<span class="skill-badge-match">{s}</span>' for s in cat_skills)
                st.markdown(f"**{cat_name}:** ")
                st.markdown(f'<div>{badges}</div>', unsafe_allow_html=True)
        else:
            st.info("No categorized skills detected.")

    # ──────────────────────────────────────────
    # TAB 2: Resume Quality Check
    # ──────────────────────────────────────────
    with tab2:
        qs = quality_result["quality_score"]
        if qs >= 70:
            q_class, q_msg = "score-green", "Strong Resume Structure"
        elif qs >= 45:
            q_class, q_msg = "score-orange", "Decent — Some Improvements Needed"
        else:
            q_class, q_msg = "score-red", "Needs Significant Improvement"

        st.markdown(f"""
        <div class="score-container">
            <div class="score-circle {q_class}">
                <div class="score-value">{qs}%</div>
                <div class="score-label">Quality</div>
            </div>
        </div>
        <div style="text-align:center; margin-top:-10px;">
            <span style="font-size:1.1rem; color:#e0e0e0;">{q_msg}</span>
        </div>
        """, unsafe_allow_html=True)

        # Stats
        st.markdown(f"""
        <div class="stats-row">
            <div class="stat-card">
                <div class="stat-number">{quality_result['word_count']}</div>
                <div class="stat-label">Words</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{len(quality_result['sections_found'])}</div>
                <div class="stat-label">Sections Found</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" style="color:#10b981;">{len(quality_result['action_verbs_found'])}</div>
                <div class="stat-label">Action Verbs</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" style="color:#ef4444;">{len(quality_result['weak_phrases_found'])}</div>
                <div class="stat-label">Weak Phrases</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Quality Checks
        st.markdown("#### ✅ Quality Checklist")
        checks = quality_result["checks"]
        check_cols = st.columns(2)
        check_items = list(checks.items())
        half = len(check_items) // 2 + 1
        for col_idx, chunk in enumerate([check_items[:half], check_items[half:]]):
            with check_cols[col_idx]:
                for check_name, passed in chunk:
                    if passed:
                        st.markdown(f'<span class="check-pass">✅ {check_name}</span>', unsafe_allow_html=True)
                    else:
                        st.markdown(f'<span class="check-fail">❌ {check_name}</span>', unsafe_allow_html=True)

        # Sections
        sec_col1, sec_col2 = st.columns(2)
        with sec_col1:
            st.markdown("#### 📂 Sections Found")
            for s in quality_result["sections_found"]:
                st.success(s)
        with sec_col2:
            st.markdown("#### 📂 Sections Missing")
            for s in quality_result["sections_missing"]:
                st.warning(s)

        # Action verbs
        if quality_result["action_verbs_found"]:
            st.markdown("#### 💪 Strong Action Verbs Used")
            verb_badges = "".join(f'<span class="skill-badge-match">{v}</span>' for v in quality_result["action_verbs_found"])
            st.markdown(f'<div>{verb_badges}</div>', unsafe_allow_html=True)

        if quality_result["weak_phrases_found"]:
            st.markdown("#### ⚠️ Weak Phrases Detected")
            for wp in quality_result["weak_phrases_found"]:
                st.error(f'"{wp}" — replace with action-oriented language')

        # Suggestions
        if quality_result["suggestions"]:
            st.markdown("#### 💡 Quality Improvement Tips")
            for tip in quality_result["suggestions"]:
                st.info(f"→ {tip}")

    # ──────────────────────────────────────────
    # TAB 3: Keyword Analysis
    # ──────────────────────────────────────────
    with tab3:
        kd = keyword_result["density_score"]
        if kd >= 60:
            k_class, k_msg = "score-green", "Great Keyword Coverage"
        elif kd >= 35:
            k_class, k_msg = "score-orange", "Moderate — Add More JD Keywords"
        else:
            k_class, k_msg = "score-red", "Low — Your Resume Missing Key Terms"

        st.markdown(f"""
        <div class="score-container">
            <div class="score-circle {k_class}">
                <div class="score-value">{kd}%</div>
                <div class="score-label">Keywords</div>
            </div>
        </div>
        <div style="text-align:center; margin-top:-10px;">
            <span style="font-size:1.1rem; color:#e0e0e0;">{k_msg}</span>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class="stats-row">
            <div class="stat-card">
                <div class="stat-number" style="color:#10b981;">{len(keyword_result['found_in_resume'])}</div>
                <div class="stat-label">Found in Resume</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" style="color:#ef4444;">{len(keyword_result['missing_from_resume'])}</div>
                <div class="stat-label">Missing from Resume</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{len(keyword_result['jd_keywords'])}</div>
                <div class="stat-label">Total JD Keywords</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("#### 🔑 Keywords Found in Resume")
        if keyword_result["found_in_resume"]:
            badges = "".join(f'<span class="keyword-found">{kw}</span>' for kw in keyword_result["found_in_resume"])
            st.markdown(f'<div>{badges}</div>', unsafe_allow_html=True)
        else:
            st.info("No JD keywords found in your resume.")

        st.markdown("#### 🔑 Keywords Missing from Resume")
        if keyword_result["missing_from_resume"]:
            badges = "".join(f'<span class="keyword-miss">{kw}</span>' for kw in keyword_result["missing_from_resume"])
            st.markdown(f'<div>{badges}</div>', unsafe_allow_html=True)
            st.info("💡 **Tip:** Try naturally incorporating these keywords into your experience bullets and skills section.")
        else:
            st.info("🎉 All JD keywords are present in your resume!")

    # ──────────────────────────────────────────
    # TAB 4: AI Insights (Gemini)
    # ──────────────────────────────────────────
    with tab4:
        with st.spinner("✨ Generating AI insights (10-20 seconds)..."):
            try:
                configure_apis(gemini_key=GEMINI_API_KEY, groq_key=GROQ_API_KEY)
                ai_result = analyze_resume(
                    resume_text=resume_text,
                    job_description=job_description,
                    matched_skills=matched_skills,
                    missing_skills=missing_skills,
                    ats_score=ats_score,
                )
            except RuntimeError as e:
                st.warning(str(e))
                ai_result = None
            except Exception as e:
                st.warning(f"Could not generate AI feedback: {e}")
                ai_result = None

        if ai_result:
            with st.expander("📝  Resume Feedback", expanded=True):
                st.markdown(ai_result.get("feedback", "No feedback generated."))
            with st.expander("💡  Improvement Suggestions"):
                st.markdown(ai_result.get("improvements", "No suggestions generated."))
            with st.expander("❓  Interview Questions"):
                st.markdown(ai_result.get("interview_questions", "No questions generated."))
            with st.expander("🗺️  Learning Roadmap"):
                st.markdown(ai_result.get("learning_roadmap", "No roadmap generated."))
        else:
            st.info(
                "AI feedback is currently unavailable due to rate limits. "
                "All other analysis (ATS score, quality check, keyword analysis) works perfectly. "
                "Try again in a minute."
            )

    # ══════════════════════════════════════════
    # Download Full Report
    # ══════════════════════════════════════════
    st.markdown("---")
    st.markdown("### 📥 Download Full Analysis Report")

    report = f"""
═══════════════════════════════════════════
       AI RESUME ANALYSIS REPORT
═══════════════════════════════════════════

📊 ATS SCORE: {ats_score}%
Matched Skills ({len(matched_skills)}): {', '.join(matched_skills) if matched_skills else 'None'}
Missing Skills ({len(missing_skills)}): {', '.join(missing_skills) if missing_skills else 'None'}
Bonus Skills ({len(extra_skills)}): {', '.join(extra_skills) if extra_skills else 'None'}

═══════════════════════════════════════════
📝 RESUME QUALITY SCORE: {quality_result['quality_score']}%
═══════════════════════════════════════════
Word Count: {quality_result['word_count']}
Sections Found: {', '.join(quality_result['sections_found'])}
Sections Missing: {', '.join(quality_result['sections_missing'])}
Action Verbs Used: {', '.join(quality_result['action_verbs_found']) if quality_result['action_verbs_found'] else 'None'}
Weak Phrases: {', '.join(quality_result['weak_phrases_found']) if quality_result['weak_phrases_found'] else 'None'}

Quality Checklist:
"""
    for check_name, passed in quality_result["checks"].items():
        report += f"  {'✅' if passed else '❌'} {check_name}\n"

    report += f"""
Suggestions:
"""
    for tip in quality_result["suggestions"]:
        report += f"  → {tip}\n"

    report += f"""
═══════════════════════════════════════════
🔑 KEYWORD DENSITY SCORE: {keyword_result['density_score']}%
═══════════════════════════════════════════
JD Keywords Found in Resume: {', '.join(keyword_result['found_in_resume']) if keyword_result['found_in_resume'] else 'None'}
JD Keywords Missing from Resume: {', '.join(keyword_result['missing_from_resume']) if keyword_result['missing_from_resume'] else 'None'}
"""

    if ai_result:
        report += f"""
═══════════════════════════════════════════
🤖 AI FEEDBACK
═══════════════════════════════════════════

RESUME FEEDBACK:
{ai_result.get('feedback', 'N/A')}

IMPROVEMENT SUGGESTIONS:
{ai_result.get('improvements', 'N/A')}

INTERVIEW QUESTIONS:
{ai_result.get('interview_questions', 'N/A')}

LEARNING ROADMAP:
{ai_result.get('learning_roadmap', 'N/A')}
"""

    st.download_button(
        label="📥 Download Full Report",
        data=report,
        file_name="resume_analysis_report.txt",
        mime="text/plain",
        use_container_width=True,
    )

    st.markdown("")
    st.caption("🎯 AI Resume Analyzer — Upload a different resume or job description to analyze again.")
