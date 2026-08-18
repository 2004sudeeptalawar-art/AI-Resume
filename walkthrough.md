# AI Resume Screening Agent - Walkthrough & Verification Report

The **AI Resume Screening Agent** has been built, tested, and verified end-to-end inside `C:\Users\kioskUser0\.gemini\antigravity\scratch\AI-Resume-Screening-Agent`.

---

## 🎯 What Was Built

### 1. Multi-Format Resume Parser (`resume_parser.py`)
- **PyPDF2 / pypdf**: Extracts full text across multi-page PDF documents.
- **python-docx**: Extracts paragraphs, headings, and tabular cells from `.docx` files.
- **TXT Parser**: Multi-encoding fallback support (`utf-8`, `latin-1`, `cp1252`).
- **Text Normalization**: Strips irregular whitespace, non-printable characters, standardizes bullet points, and derives candidate names automatically from resume headers or filenames.
- **Resilient Error Handling**: Safely handles empty or unreadable files without crashing.

### 2. Explainable NLP Scoring Engine (`scoring.py`)
- **TF-IDF Vectorizer + Cosine Similarity (60% weight)**: Uses unigram and bigram word representations (`ngram_range=(1, 2)`) with English stop-word filtering to compute semantic document alignment.
- **Skill Extraction & Matching (30% weight)**: Domain dictionary with regex boundary protection (handling special symbols like `C++`, `C#`, `.NET`, `CI/CD`) to detect **Matched Skills** and **Missing Skills**.
- **Experience Match (10% weight)**: Extracts and scores career seniority mentions.
- **Weighted Composite Score**:
  $$\text{Final Score} = (0.60 \times \text{NLP Similarity}) + (0.30 \times \text{Skill Match}) + (0.10 \times \text{Experience Match})$$

### 3. AI Explanation & Recommendation Agent (`ai_agent.py`)
- **OpenAI API Integration**: Calls `gpt-4o-mini` with a structured schema to output:
  - Recommendation status (`Strong Shortlist`, `Shortlist`, `Review / Borderline`, `Not Recommended`)
  - Key candidate strengths
- **Live LLM Integration (Groq & OpenAI)**:
  - **Groq Cloud (`gsk_...`)**: Ultra-low latency LPU inference with `groq/compound-mini` and `qwen/qwen3.6-27b`.
  - **OpenAI (`sk-...`)**: Supports `gpt-4o-mini` and `gpt-3.5-turbo`.
  - Outputs structured recruiter insights:
    - Recommendation status (`Strong Shortlist`, `Shortlist`, `Review / Borderline`, `Not Recommended`)
    - Key candidate strengths
    - Key gaps / missing qualifications
    - Recruiter summary rationale
- **Intelligent Fallback Engine**: If no API key is configured or network is unavailable, the agent uses a rule-based AI reasoning engine to produce explainable feedback so the system never fails.

### 4. Recruiter Web Interface (`app.py`)
- **Modern Streamlit Dashboard** styled with custom CSS.
- Dual Job Description inputs (text area + TXT/PDF file upload + 1-click sample JD loader).
- Batch resume uploader (multi-file PDF, DOCX, TXT + 1-click loader for 11 diverse test resumes).
- Interactive candidate leaderboard, score breakdowns, visual skill badges (green for matched, red for missing), and candidate detail cards.
- **CSV & JSON Export** of all results and scores.

---

## 🧪 Verification & Test Results

The test suite `test_agent.py` was executed with all 11 test cases passing with live API integration:

```text
Ran 11 tests in 17.079s

[PASS] Test 1:  Job description loaded and parsed skills correctly.
[PASS] Test 2:  PDF resume parsing succeeded (PyPDF2).
[PASS] Test 3:  DOCX resume parsing succeeded (python-docx).
[PASS] Test 4:  TXT resume parsing succeeded.
[PASS] Test 5:  Successfully batch-parsed 11 resumes.
[PASS] Test 6:  TF-IDF similarity verified (High Match: 41.8%, Low Match: 0.0%).
[PASS] Test 7:  Skill matching verified (Matched vs Missing skills).
[PASS] Test 8:  Ranking verified:
                • Top Match: Rahul Sharma (89.6% - Strong Shortlist)
                • Bottom Match: Amitabh Roy (12.5% - Not Recommended)
[PASS] Test 9:  Live AI evaluation verified (Groq AI Live LPU Engine: groq/compound-mini).
[PASS] Test 10: CSV export generation verified.
[PASS] Test 11: Invalid / empty file handling verified.

OK
```

---

## 🎬 6-Step Interview Demo Guide

1. **Start the Application**:
   ```bash
   cd C:\Users\kioskUser0\.gemini\antigravity\scratch\AI-Resume-Screening-Agent
   streamlit run app.py
   ```
2. **Access Web UI**: Open `http://localhost:8501`.
3. **Load Sample JD**: Click **"📄 Load Sample Job Description"** (Python Full Stack Developer).
4. **Load Sample Resumes**: Click **"📂 Load 11 Diverse Sample Resumes"**.
5. **Run Screening**: Click **"🚀 Screen Resumes"**.
6. **Showcase Output**:
   - **Leaderboard**: Show candidate rankings descending by score.
   - **Detailed Cards**: Expand Rahul Sharma (Top match) and Amitabh Roy (Unrelated profile) to showcase matched/missing skill badges and AI reasoning.
   - **Download CSV**: Click **"📄 Download Results as CSV"** to export the candidate ledger.
