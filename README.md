# AI Resume Analyzer

An AI-powered web application that analyzes resumes against job descriptions, providing ATS scoring, skill gap analysis, resume quality checks, and personalized AI feedback.

## Features

- **ATS Score Calculation** — Instantly calculates how well your resume matches a job description using skill-based matching
- **Skill Gap Analysis** — Identifies matched skills, missing skills, and bonus skills in your resume
- **Resume Quality Check** — Evaluates resume structure, section completeness, action verb usage, and formatting
- **Keyword Density Analysis** — Compares job description keywords against your resume to find coverage gaps
- **AI-Powered Insights** — Generates personalized feedback, improvement suggestions, interview questions, and a learning roadmap using LLMs
- **Downloadable Report** — Export the full analysis as a text file

## Tech Stack

- **Python** — Core language
- **Groq API (Llama 3.3 70B)** — Primary LLM for AI analysis (fast, free tier)
- **Google Gemini API** — Fallback LLM with automatic model switching
- **pdfplumber** — PDF text extraction
- **Streamlit** — Web application framework
- **python-dotenv** — Environment variable management

## Architecture

```
resume_analyzer/
├── app.py                 # Main Streamlit UI (entry point)
├── pdf_extractor.py       # PDF text extraction using pdfplumber
├── skill_matcher.py       # Skill extraction & ATS score calculation
├── gemini_analyzer.py     # Dual LLM integration (Groq + Gemini)
├── resume_quality.py      # Resume quality & keyword density analysis
├── skills_database.py     # Curated database of 200+ tech & soft skills
├── requirements.txt       # Python dependencies
└── .env                   # API keys (not committed)
```

## How It Works

1. User uploads a PDF resume and pastes a job description
2. **pdfplumber** extracts text from the PDF
3. **Skill Matcher** scans both texts against a 200+ skill database using regex
4. **ATS Score** is calculated: `(matched skills / total job skills) × 100`
5. **Resume Quality Checker** evaluates structure, sections, action verbs, and formatting
6. **Keyword Density Analyzer** compares JD keywords against the resume
7. **LLM (Groq/Gemini)** generates AI-powered feedback, suggestions, interview questions, and a learning roadmap
8. Results are displayed in 4 organized tabs with a downloadable report

## Setup & Run

### Prerequisites
- Python 3.10+
- A free [Groq API key](https://console.groq.com/keys)
- (Optional) A free [Google Gemini API key](https://aistudio.google.com/apikey)

### Installation

```bash
# Clone the repository
git clone https://github.com/Heena0807/resume_analyzer.git
cd resume_analyzer

# Install dependencies
pip install -r requirements.txt

# Create .env file with your API keys
echo "GROQ_API_KEY=your_groq_key_here" > .env
echo "GEMINI_API_KEY=your_gemini_key_here" >> .env

# Run the app
streamlit run app.py
```

The app will open at `http://localhost:8501`

## API Fallback System

The app uses a **dual-LLM fallback architecture**:
1. **Primary**: Groq API (Llama 3.3 70B) — fast, generous free limits
2. **Fallback**: Google Gemini API — used if Groq is rate-limited
3. **Graceful degradation**: ATS score, skill matching, and quality checks work without any API (100% local)

## License

MIT
