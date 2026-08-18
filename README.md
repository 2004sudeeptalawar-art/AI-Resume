# 🎯 AI Resume Screening Agent

An intelligent, explainable AI screening and ranking system built with **Python, Streamlit, scikit-learn, and the OpenAI API**. It automatically ingests job descriptions and candidate resumes across multiple formats (PDF, DOCX, TXT), performs semantic text analysis, matches core skill competencies, calculates transparent composite scores, and generates actionable hiring evaluations for technical recruiters.

---

## 🏗️ Architecture & Processing Workflow

```text
┌────────────────────────────────────────────────────────┐
│               Streamlit Web Application                │
│    (Interactive Dashboard, File Uploader, Filters)    │
└───────────────────────────┬────────────────────────────┘
                            │
              1. Upload Job Description (Text/PDF)
              2. Upload 10+ Candidate Resumes (PDF/DOCX/TXT)
                            ↓
┌────────────────────────────────────────────────────────┐
│             Multi-Format Resume Parser                 │
│      • PyPDF2 / pypdf  • python-docx  • UTF-8 TXT      │
│      • Text normalization & Header Name Extraction     │
└───────────────────────────┬────────────────────────────┘
                            ↓
┌────────────────────────────────────────────────────────┐
│              Explainable NLP Scoring Engine            │
│   • TF-IDF N-Gram Vectorizer + Cosine Similarity (60%) │
│   • Regex Skill Boundary Extraction & Matching (30%)   │
│   • Career Experience Alignment (10%)                  │
└───────────────────────────┬────────────────────────────┘
                            ↓
┌────────────────────────────────────────────────────────┐
│        AI Explanation & Recommendation Agent           │
│   • OpenAI API (GPT-4o-mini structured analysis)       │
│   • Intelligent Rule-Based Fallback Reasoning Engine   │
└───────────────────────────┬────────────────────────────┘
                            ↓
┌────────────────────────────────────────────────────────┐
│               Recruiter Deliverables & UI              │
│   • Ranked Candidate Leaderboard                       │
│   • Matched / Missing Skill Badges                     │
│   • Strengths & Gaps Analysis                          │
│   • CSV & JSON Export                                  │
└────────────────────────────────────────────────────────┘
```

---

## 🌟 Key Features

1. **Multi-Format Ingestion**: Supports `.pdf`, `.docx`, and `.txt` resumes with robust error handling for empty or malformed files.
2. **Explainable Composite Scoring Formula**:
   $$\text{Final Score} = (0.60 \times \text{NLP Similarity}) + (0.30 \times \text{Skill Match}) + (0.10 \times \text{Experience Match})$$
   - **60% TF-IDF Cosine Similarity**: Captures context, responsibilities, and domain vocabulary.
   - **30% Skill Match**: Direct overlap of required technical skills against candidate profile.
   - **10% Experience Alignment**: Verifies seniority/years of experience.
3. **Skill Gap Diagnostics**: Displays color-coded visual badges for **Matched Skills** (green) and **Missing Skills** (red).
4. **AI Reasoning Engine with Offline Fallback**:
   - Integrates with the **OpenAI API** (`gpt-4o-mini`) for structured candidate assessments.
   - Seamlessly switches to an **Explainable Rule-Based AI Engine** if an API key is missing or quota is exceeded.
5. **Instant 1-Click Demo**: Includes sample job description and 11 pre-generated diverse candidate resumes.
6. **Data Export**: Export complete candidate scoring matrices to CSV and JSON.

---

## 📁 Project Structure

```
AI-Resume-Screening-Agent/
├── app.py                  # Streamlit Web UI Application
├── resume_parser.py        # PDF, DOCX, TXT Parsing & Text Normalization
├── scoring.py              # TF-IDF, Skill Extraction, and Composite Scoring
├── ai_agent.py             # OpenAI API Client & Intelligent Fallback Engine
├── generate_sample_data.py # Sample Resume (PDF/DOCX/TXT) & JD Generator
├── test_agent.py           # Comprehensive Automated Test Suite (13 tests)
├── requirements.txt        # Python Dependencies
├── .env.example            # Environment variables template
├── .env                    # Local environment configuration
├── .gitignore              # Git ignore rules
├── data/
│   ├── job_description.txt # Target JD: Python Full Stack Developer
│   └── resumes/            # 11 realistic test resumes in diverse formats
└── output/                 # Output folder for exported screening reports
```

---

## 🚀 Quick Start Guide

### 1. Installation

Clone or navigate to the project directory and install the requirements:

```bash
pip install -r requirements.txt
```

### 2. (Optional) Configure OpenAI API Key

Create or edit `.env`:

```env
OPENAI_API_KEY=sk-your-actual-openai-api-key
```

*(Note: If you do not provide an API key, the application will automatically run in explainable offline fallback mode without errors).*

### 3. Generate Sample Dataset

Run the data generator to create the 11 sample resumes and sample job description:

```bash
python generate_sample_data.py
```

### 4. Run Automated Test Suite

Verify all 13 components of the screening agent:

```bash
python test_agent.py
```

### 5. Launch the Streamlit Web Application

```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`.

---

## 🎬 Demo Walkthrough (6 Steps)

1. **Open App**: Navigate to `http://localhost:8501`.
2. **Load Job Description**: Click **"📄 Load Sample Job Description"** (Python Full Stack Developer).
3. **Load Candidate Resumes**: Click **"📂 Load 11 Diverse Sample Resumes"** (or upload your own PDF/DOCX/TXT files).
4. **Execute Screening**: Click the primary button **"🚀 Screen Resumes"**.
5. **Review Ranked Output**:
   - Inspect the **Leaderboard Table** sorted by final score descending.
   - Switch to **"🔍 Detailed Candidate Cards"** to see matched/missing skill badges, strengths, weaknesses, and AI justifications.
6. **Export Deliverable**: Navigate to **"📥 Export & CSV"** and click **"📄 Download Results as CSV"**.

---

## 🗣️ Interview Talking Points & Design Decisions

- **Why TF-IDF over simple keyword search?**
  Keyword matching alone misses context, penalizes different phrasing, and is easily gamed. TF-IDF discounts common stop words and rewards specific technical terms and domain n-grams (e.g. "REST API", "CI/CD").
- **Why a weighted composite score (60/30/10)?**
  Pure embeddings or pure skill counts alone produce false positives. Combining semantic similarity (60%), hard technical skills (30%), and experience (10%) provides an objective, transparent, and explainable score.
- **How is resilience achieved?**
  Multi-layer error handling ensures corrupt files or missing API credentials never crash the screening pipeline; intelligent fallbacks ensure 100% system availability.
