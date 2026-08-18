"""
AI Resume Screening Agent - Streamlit Application
==================================================
A modern, recruiter-focused AI web application to parse, score, rank,
and generate AI-powered hiring recommendations for candidate resumes.
"""

import os
import io
import time
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

# Import core modules
from resume_parser import parse_resume, clean_text
from scoring import score_candidate, extract_skills
from ai_agent import generate_candidate_evaluation, is_valid_openai_key

# Page Configuration
st.set_page_config(
    page_title="AI Resume Screening Agent",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load environment variables
load_dotenv()

# Custom CSS for modern, premium recruiter styling
st.markdown("""
<style>
    /* Metric Cards */
    .metric-box {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 16px;
        text-align: center;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    .metric-val {
        font-size: 26px;
        font-weight: 700;
        color: #1e293b;
        margin-top: 4px;
    }
    .metric-lbl {
        font-size: 12px;
        color: #64748b;
        text-transform: uppercase;
        font-weight: 600;
        letter-spacing: 0.5px;
    }
    
    /* Skill Badges */
    .badge-matched {
        display: inline-block;
        background-color: #dcfce7;
        color: #166534;
        font-weight: 600;
        font-size: 12px;
        padding: 3px 9px;
        border-radius: 9999px;
        margin: 2px 4px 2px 0;
        border: 1px solid #bbf7d0;
    }
    .badge-missing {
        display: inline-block;
        background-color: #fee2e2;
        color: #991b1b;
        font-weight: 600;
        font-size: 12px;
        padding: 3px 9px;
        border-radius: 9999px;
        margin: 2px 4px 2px 0;
        border: 1px solid #fecaca;
    }
    
    /* Recommendation Pills */
    .rec-strong {
        background-color: #15803d;
        color: white;
        padding: 4px 10px;
        border-radius: 6px;
        font-weight: 600;
        font-size: 12px;
        display: inline-block;
    }
    .rec-shortlist {
        background-color: #2563eb;
        color: white;
        padding: 4px 10px;
        border-radius: 6px;
        font-weight: 600;
        font-size: 12px;
        display: inline-block;
    }
    .rec-review {
        background-color: #d97706;
        color: white;
        padding: 4px 10px;
        border-radius: 6px;
        font-weight: 600;
        font-size: 12px;
        display: inline-block;
    }
    .rec-reject {
        background-color: #dc2626;
        color: white;
        padding: 4px 10px;
        border-radius: 6px;
        font-weight: 600;
        font-size: 12px;
        display: inline-block;
    }

    /* Candidate Detail Card */
    .candidate-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 16px;
        box-shadow: 0 2px 5px rgba(0,0,0,0.03);
    }
</style>
""", unsafe_allow_html=True)


def get_sample_jd() -> str:
    """Loads sample job description from data/job_description.txt if available."""
    jd_path = os.path.join("data", "job_description.txt")
    if os.path.exists(jd_path):
        try:
            with open(jd_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception:
            pass
    return (
        "Job Title: Senior Python Full Stack Developer\n"
        "Experience Required: 3-5+ years of experience\n\n"
        "Responsibilities:\n"
        "- Build scalable backend REST APIs using Python, FastAPI, and Django.\n"
        "- Create responsive frontend user interfaces using React, TypeScript, HTML5, CSS3, and Tailwind CSS.\n"
        "- Optimize relational databases with PostgreSQL, MySQL, and caching with Redis.\n"
        "- Containerize microservices with Docker and deploy to AWS with CI/CD GitHub Actions.\n"
        "- Write comprehensive Unit Tests with PyTest and maintain code quality in an Agile team.\n\n"
        "Required Skills:\n"
        "Python, FastAPI, Django, React, TypeScript, PostgreSQL, MySQL, Docker, AWS, Git, PyTest, REST APIs, Microservices, Agile"
    )


def load_local_sample_resumes() -> list:
    """Loads sample resumes from data/resumes directory."""
    resumes_dir = os.path.join("data", "resumes")
    loaded_files = []
    if os.path.exists(resumes_dir):
        for fname in sorted(os.listdir(resumes_dir)):
            if fname.lower().endswith((".pdf", ".docx", ".txt")):
                fpath = os.path.join(resumes_dir, fname)
                try:
                    with open(fpath, "rb") as f:
                        content_bytes = f.read()
                    # Create a mock upload file object with name and getvalue()
                    file_obj = io.BytesIO(content_bytes)
                    file_obj.name = fname
                    loaded_files.append(file_obj)
                except Exception as e:
                    print(f"Error loading {fname}: {e}")
    return loaded_files


# Initialize Session State
if "screening_results" not in st.session_state:
    st.session_state.screening_results = None
if "jd_text_input" not in st.session_state:
    st.session_state.jd_text_input = ""
if "use_sample_resumes" not in st.session_state:
    st.session_state.use_sample_resumes = False


# ==========================================
# SIDEBAR
# ==========================================
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/search-in-list.png", width=64)
    st.title("Screening Agent")
    st.caption("AI-Powered Talent Matching System")
    
    st.markdown("---")
    st.subheader("⚙️ Configuration")
    
    env_key = os.getenv("GROQ_API_KEY", "") or os.getenv("OPENAI_API_KEY", "")
    has_env_key = is_valid_openai_key(env_key)
    
    api_key_input = st.text_input(
        "LLM API Key (Groq / OpenAI)",
        value="" if not has_env_key else "••••••••••••••••",
        type="password",
        help="Supports Groq (gsk_...) or OpenAI (sk-...) API keys. If omitted, uses built-in rule-based explainability engine."
    )
    
    active_api_key = None
    if api_key_input and not api_key_input.startswith("••••"):
        active_api_key = api_key_input.strip()
    elif has_env_key:
        active_api_key = env_key
        
    if is_valid_openai_key(active_api_key):
        if active_api_key.startswith("gsk_"):
            st.success("🟢 Live AI: Groq Cloud (LPU Engine)")
        else:
            st.success("🟢 Live AI: OpenAI (GPT-4o-mini)")
    else:
        st.info("🔵 Offline Mode: Explainable AI Fallback Engine")

    st.markdown("---")
    st.subheader("📊 Scoring Architecture")
    st.markdown("""
    - **60%** NLP TF-IDF Cosine Similarity
    - **30%** Technical Skill Overlap
    - **10%** Experience Alignment
    """)
    
    st.markdown("---")
    st.subheader("💡 Demo Quick Start")
    if st.button("⚡ 1-Click Load Sample Demo Data", use_container_width=True):
        st.session_state.jd_text_input = get_sample_jd()
        st.session_state.use_sample_resumes = True
        st.success("Loaded Python Full Stack JD & 11 Sample Resumes!")
        st.rerun()


# ==========================================
# MAIN INTERFACE
# ==========================================

# Header Banner
st.title("🎯 AI Resume Screening Agent")
st.markdown("Automated resume parsing, NLP semantic matching, skill gap analysis, and explainable AI hiring recommendations.")

col_left, col_right = st.columns([1.1, 1.1], gap="large")

# ----------------------------------------------------
# Step 1: Job Description Input
# ----------------------------------------------------
with col_left:
    st.subheader("1️⃣ Job Description")
    
    jd_upload = st.file_uploader(
        "Upload Job Description (.txt or .pdf)",
        type=["txt", "pdf"],
        key="jd_uploader",
        help="Upload JD file or paste the description below."
    )
    
    if jd_upload is not None:
        parsed_jd = parse_resume(jd_upload, jd_upload.name)
        if parsed_jd["success"]:
            st.session_state.jd_text_input = parsed_jd["cleaned_text"]
            st.success(f"Loaded: {jd_upload.name}")
        else:
            st.error(parsed_jd["error"])

    jd_text = st.text_area(
        "Job Description Text / Requirements",
        value=st.session_state.jd_text_input,
        height=220,
        placeholder="Paste role requirements, responsibilities, and required tech stack here...",
        key="jd_textarea"
    )
    
    # Sync back to session state
    st.session_state.jd_text_input = jd_text
    
    if st.button("📄 Load Sample Job Description", key="btn_sample_jd"):
        st.session_state.jd_text_input = get_sample_jd()
        st.rerun()

    # Display detected skills in JD
    if jd_text.strip():
        extracted_jd_skills = extract_skills(jd_text)
        if extracted_jd_skills:
            st.markdown(f"**Detected Role Skills ({len(extracted_jd_skills)}):**")
            badges_html = "".join([f'<span class="badge-matched">{s}</span>' for s in sorted(extracted_jd_skills)])
            st.markdown(badges_html, unsafe_allow_html=True)


# ----------------------------------------------------
# Step 2: Resume Uploads
# ----------------------------------------------------
with col_right:
    st.subheader("2️⃣ Candidate Resumes")
    
    uploaded_resumes = st.file_uploader(
        "Upload Resumes (.pdf, .docx, .txt)",
        type=["pdf", "docx", "doc", "txt"],
        accept_multiple_files=True,
        help="Upload 1 to 20+ candidate resumes for batch screening."
    )
    
    # Quick button to load pre-built 11 sample resumes
    c_btn1, c_btn2 = st.columns([1, 1])
    with c_btn1:
        if st.button("📂 Load 11 Diverse Sample Resumes"):
            st.session_state.use_sample_resumes = True
            st.rerun()
    with c_btn2:
        if st.session_state.use_sample_resumes:
            if st.button("❌ Clear Sample Resumes"):
                st.session_state.use_sample_resumes = False
                st.rerun()

    # Determine active list of resumes to process
    active_resumes = []
    if uploaded_resumes:
        active_resumes = list(uploaded_resumes)
        st.info(f"📁 {len(active_resumes)} file(s) selected from uploader.")
    elif st.session_state.use_sample_resumes:
        active_resumes = load_local_sample_resumes()
        if active_resumes:
            st.success(f"📁 {len(active_resumes)} sample candidate resumes loaded from dataset.")
        else:
            st.warning("Sample resumes not found in data/resumes. Run generate_sample_data.py first.")

    # Show preview count
    if active_resumes:
        with st.expander(f"📋 Queued Files ({len(active_resumes)})", expanded=False):
            for i, r in enumerate(active_resumes, 1):
                st.write(f"{i}. `{getattr(r, 'name', f'Resume_{i}')}`")


# ----------------------------------------------------
# Step 3: Screening Execution
# ----------------------------------------------------
st.markdown("---")

col_btn_center, _ = st.columns([2, 5])
with col_btn_center:
    screen_clicked = st.button(
        "🚀 Screen Resumes",
        type="primary",
        use_container_width=True,
        disabled=not (bool(jd_text.strip()) and bool(active_resumes))
    )

if screen_clicked:
    if not jd_text.strip():
        st.error("Please provide a Job Description before screening.")
    elif not active_resumes:
        st.error("Please upload or load at least one resume.")
    else:
        results = []
        progress_bar = st.progress(0)
        status_box = st.empty()
        
        total_resumes = len(active_resumes)
        
        for idx, resume_file in enumerate(active_resumes):
            fname = getattr(resume_file, "name", f"Resume_{idx+1}")
            status_box.markdown(f"⏳ **Processing ({idx+1}/{total_resumes}):** `{fname}`...")
            
            # Step A: Parse Resume
            parse_res = parse_resume(resume_file, fname)
            
            if not parse_res["success"]:
                results.append({
                    "rank": 0,
                    "candidate_name": parse_res["candidate_name"],
                    "filename": fname,
                    "final_score": 0.0,
                    "nlp_similarity": 0.0,
                    "skill_score": 0.0,
                    "exp_score": 0.0,
                    "matched_skills": [],
                    "missing_skills": [],
                    "recommendation": "Error / Unreadable",
                    "recommendation_badge": "danger",
                    "strengths": ["File could not be parsed"],
                    "gaps": [parse_res.get("error", "Corrupt file")],
                    "explanation": f"Failed to extract readable text: {parse_res.get('error')}",
                    "source": "Parser Exception",
                    "raw_text": ""
                })
            else:
                resume_clean = parse_res["cleaned_text"]
                candidate_name = parse_res["candidate_name"]
                
                # Step B: Score Candidate (TF-IDF + Skills + Experience)
                scores = score_candidate(jd_text, resume_clean, candidate_name)
                
                # Step C: AI Evaluation (OpenAI or Explainable Rule Fallback)
                ai_eval = generate_candidate_evaluation(
                    jd_text=jd_text,
                    resume_text=resume_clean,
                    score_data=scores,
                    api_key=active_api_key
                )
                
                # Combine result record
                record = {
                    "filename": fname,
                    "candidate_name": candidate_name,
                    "final_score": scores["final_score"],
                    "nlp_similarity": scores["nlp_similarity"],
                    "skill_score": scores["skill_score"],
                    "exp_score": scores["exp_score"],
                    "matched_skills": scores["matched_skills"],
                    "missing_skills": scores["missing_skills"],
                    "recommendation": ai_eval["recommendation"],
                    "recommendation_badge": ai_eval["recommendation_badge"],
                    "strengths": ai_eval["strengths"],
                    "gaps": ai_eval["gaps"],
                    "explanation": ai_eval["explanation"],
                    "source": ai_eval["source"],
                    "raw_text": resume_clean[:500] + "..."
                }
                results.append(record)
                
            progress_bar.progress((idx + 1) / total_resumes)
            time.sleep(0.05)
            
        status_box.empty()
        progress_bar.empty()
        
        # Sort candidates descending by final composite score
        results = sorted(results, key=lambda x: x["final_score"], reverse=True)
        
        # Assign rank 1..N
        for r_idx, item in enumerate(results, 1):
            item["rank"] = r_idx
            
        st.session_state.screening_results = results
        st.success(f"✅ Screening completed for {len(results)} candidate(s)!")


# ==========================================
# RESULTS VIEW & EXPORT
# ==========================================
if st.session_state.screening_results:
    data = st.session_state.screening_results
    
    st.markdown("---")
    st.subheader("🏆 Candidate Rankings & Screening Summary")
    
    # 1. Summary Metrics
    total_screened = len(data)
    shortlisted = sum(1 for d in data if "shortlist" in d["recommendation"].lower())
    review_count = sum(1 for d in data if "review" in d["recommendation"].lower() or "borderline" in d["recommendation"].lower())
    avg_score = sum(d["final_score"] for d in data) / max(1, total_screened)
    top_candidate = data[0]["candidate_name"] if data else "N/A"
    
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-lbl">Total Candidates</div>
            <div class="metric-val">{total_screened}</div>
        </div>
        """, unsafe_allow_html=True)
    with m2:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-lbl">Top Match</div>
            <div class="metric-val" style="font-size: 20px; color: #2563eb;">{top_candidate}</div>
        </div>
        """, unsafe_allow_html=True)
    with m3:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-lbl">Shortlisted</div>
            <div class="metric-val" style="color: #16a34a;">{shortlisted}</div>
        </div>
        """, unsafe_allow_html=True)
    with m4:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-lbl">Average Score</div>
            <div class="metric-val">{avg_score:.1f}%</div>
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown("<br>", unsafe_allow_html=True)

    # 2. Tab Navigation for Results
    tab_table, tab_cards, tab_export = st.tabs(["📊 Leaderboard Table", "🔍 Detailed Candidate Cards", "📥 Export & CSV"])
    
    with tab_table:
        # Build pandas DataFrame for tabular presentation
        table_rows = []
        for d in data:
            table_rows.append({
                "Rank": f"#{d['rank']}",
                "Candidate Name": d["candidate_name"],
                "Final Score": f"{d['final_score']:.1f}%",
                "NLP Similarity": f"{d['nlp_similarity']:.1f}%",
                "Skill Match": f"{d['skill_score']:.1f}%",
                "Matched Skills Count": len(d["matched_skills"]),
                "Missing Skills Count": len(d["missing_skills"]),
                "Recommendation": d["recommendation"],
                "File": d["filename"]
            })
            
        df = pd.DataFrame(table_rows)
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Rank": st.column_config.TextColumn("Rank", width="small"),
                "Candidate Name": st.column_config.TextColumn("Candidate Name", width="medium"),
                "Final Score": st.column_config.TextColumn("Final Score (Weighted)", width="small"),
                "Recommendation": st.column_config.TextColumn("AI Recommendation", width="medium"),
            }
        )

    with tab_cards:
        # Filter selector
        filter_rec = st.selectbox(
            "Filter Candidates by Recommendation:",
            ["All Candidates", "Shortlisted / Strong Shortlist", "Review / Borderline", "Not Recommended"]
        )
        
        for d in data:
            # Apply filter
            rec_low = d["recommendation"].lower()
            if filter_rec == "Shortlisted / Strong Shortlist" and "shortlist" not in rec_low:
                continue
            if filter_rec == "Review / Borderline" and ("review" not in rec_low and "borderline" not in rec_low):
                continue
            if filter_rec == "Not Recommended" and "not" not in rec_low and "reject" not in rec_low and "error" not in rec_low:
                continue

            # Determine pill class
            if "strong" in rec_low:
                pill_class = "rec-strong"
            elif "shortlist" in rec_low:
                pill_class = "rec-shortlist"
            elif "review" in rec_low or "borderline" in rec_low:
                pill_class = "rec-review"
            else:
                pill_class = "rec-reject"

            with st.expander(f"#{d['rank']} - {d['candidate_name']} ({d['final_score']:.1f}%) — {d['recommendation']}", expanded=(d['rank'] <= 3)):
                st.markdown(f"""
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                    <div>
                        <h3 style="margin: 0; color: #0f172a;">{d['candidate_name']}</h3>
                        <small style="color: #64748b;">Source File: <code>{d['filename']}</code></small>
                    </div>
                    <div>
                        <span class="{pill_class}">{d['recommendation']}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Score Breakdown Gauges
                sc1, sc2, sc3, sc4 = st.columns(4)
                sc1.metric("Final Score (Weighted)", f"{d['final_score']:.1f}%")
                sc2.metric("NLP TF-IDF Similarity (60%)", f"{d['nlp_similarity']:.1f}%")
                sc3.metric("Skill Match Score (30%)", f"{d['skill_score']:.1f}%")
                sc4.metric("Experience Match (10%)", f"{d['exp_score']:.1f}%")
                
                st.markdown("---")
                
                # Skills Breakdown
                sk_col1, sk_col2 = st.columns(2)
                with sk_col1:
                    st.markdown(f"**✅ Matched Skills ({len(d['matched_skills'])}):**")
                    if d['matched_skills']:
                        m_html = "".join([f'<span class="badge-matched">{s}</span>' for s in d['matched_skills']])
                        st.markdown(m_html, unsafe_allow_html=True)
                    else:
                        st.write("None detected")
                        
                with sk_col2:
                    st.markdown(f"**❌ Missing Role Skills ({len(d['missing_skills'])}):**")
                    if d['missing_skills']:
                        miss_html = "".join([f'<span class="badge-missing">{s}</span>' for s in d['missing_skills']])
                        st.markdown(miss_html, unsafe_allow_html=True)
                    else:
                        st.write("None (All required skills covered)")

                st.markdown("---")
                
                # AI Recruiter Explanation & Reasoning
                st.markdown("#### 🤖 AI Recruiter Rationale")
                st.info(d["explanation"])
                
                re_col1, re_col2 = st.columns(2)
                with re_col1:
                    st.markdown("**Key Candidate Strengths:**")
                    for s in d["strengths"]:
                        st.markdown(f"- {s}")
                with re_col2:
                    st.markdown("**Identified Gaps / Risks:**")
                    for g in d["gaps"]:
                        st.markdown(f"- {g}")
                        
                st.caption(f"Reasoning Engine: `{d['source']}`")

    with tab_export:
        st.markdown("#### 📥 Export Candidate Screening Deliverables")
        st.write("Download the complete ranked candidate ledger including all score breakdowns, skills, and AI justifications.")
        
        # Prepare export dataset
        export_records = []
        for d in data:
            export_records.append({
                "Rank": d["rank"],
                "Candidate Name": d["candidate_name"],
                "Filename": d["filename"],
                "Final Score (%)": d["final_score"],
                "NLP Similarity (%)": d["nlp_similarity"],
                "Skill Match Score (%)": d["skill_score"],
                "Experience Score (%)": d["exp_score"],
                "Matched Skills": "; ".join(d["matched_skills"]),
                "Missing Skills": "; ".join(d["missing_skills"]),
                "Recommendation": d["recommendation"],
                "AI Explanation": d["explanation"],
                "Key Strengths": " | ".join(d["strengths"]),
                "Identified Gaps": " | ".join(d["gaps"]),
                "Source Engine": d["source"]
            })
            
        export_df = pd.DataFrame(export_records)
        csv_data = export_df.to_csv(index=False).encode('utf-8')
        json_data = export_df.to_json(orient="records", indent=2).encode('utf-8')
        
        c_exp1, c_exp2 = st.columns(2)
        with c_exp1:
            st.download_button(
                label="📄 Download Results as CSV",
                data=csv_data,
                file_name="candidate_screening_results.csv",
                mime="text/csv",
                type="primary",
                use_container_width=True
            )
        with c_exp2:
            st.download_button(
                label="📋 Download Results as JSON",
                data=json_data,
                file_name="candidate_screening_results.json",
                mime="application/json",
                use_container_width=True
            )
            
        st.markdown("##### Preview of CSV Export Data:")
        st.dataframe(export_df, use_container_width=True, hide_index=True)
